# Can't RDP

Applies to: ticket
Tested on: Windows Server 2019 / 2022 / 2025, Plesk Obsidian 18.0 for Windows, standalone IIS / Hyper-V & KVM guests, 2026-11-28
SRE hooks: `on_alert` (if server-down alert), `on_check` (log checks to timeline), `on_stop_point` (escalate / support request / security stop), `on_resolve` (validate → close / notice / RCA)

## Find your stack

Check OS version and licensing role **without** slow `Get-ComputerInfo`:

- **Control panel / console (owner-safe):** Confirm in your host portal whether the VM/dedicated server is **Running**, check whether **Plesk (`:8443`)** or your websites still load, and verify if you have an **out-of-band console** (IPMI / VNC / Hyper-V console).
- **Over WinRM / Console PowerShell (read-only):**
  ```powershell
  Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion' | Select-Object ProductName, DisplayVersion, CurrentBuild
  Get-Service TermService, UmRdpService, SessionEnv
  ```
  *(If OS is Windows Server 2012 R2 or older, flag as unsupported before deep troubleshooting.)*

## First look: in the control panel

Read-only checks when RDP is unreachable:

- **Host portal (VPS / dedicated):** Check VM power state (is it paused in Hyper-V `Critical` state due to full host storage, or stuck on a UEFI/Recovery screen in the out-of-band console?).
- **Plesk for Windows (`:8443`):** If Plesk and hosted websites still respond while RDP fails, the server OS is up—the fault is isolated to RDP, firewall, session limits, or `C:\` disk space.
- **Generic fallback:** Test from a second network (mobile hotspot) to rule out your office/ISP firewall blocking TCP `3389`, and open your host's KVM/VNC console to see what is on screen.

## First look: GUI and PowerShell

Run via out-of-band console or WinRM (read-only; `on_check` appends summary to `sre/templates/incident-timeline.md`):

```powershell
# 1. Check active & disconnected RDP sessions (2-session Admin RDP limit trap!)
qwinsta

# 2. Check RDP service, configured listening port (may differ from 3389 on hardened hosts), and C:\ free space
Get-Service TermService, UmRdpService, SessionEnv
$rdpPort = Get-ItemPropertyValue 'HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp' -Name PortNumber
Get-NetTCPConnection -LocalPort $rdpPort -State Listen -ErrorAction SilentlyContinue
Get-PSDrive C | Select-Object Name, @{N='FreeGB';E={[math]::Round($_.Free/1GB,2)}}

# 3. Check recent RDP session & RD Session Host licensing/grace-period events (use Get-WinEvent, never Get-EventLog)
Get-WinEvent -LogName 'Microsoft-Windows-TerminalServices-LocalSessionManager/Operational' -MaxEvents 15 | Select-Object TimeCreated, Id, Message
Get-WinEvent -LogName 'Microsoft-Windows-TerminalServices-RemoteConnectionManager/Admin' -MaxEvents 10 -ErrorAction SilentlyContinue | Select-Object TimeCreated, Id, Message
```

**Normal baseline:** `TermService` is `Running`, port `3389` (or configured custom port) is `Listen`, `qwinsta` has fewer than 2 active/disconnected RDP sessions (on non-RDS servers), and `C:\` has `> 5 GB` free.

## Follow-up questions

1. **Exact error message:** Does RDP time out ("can't connect"), refuse credentials, show `"no Remote Desktop License Servers available"`, disconnect after 60 minutes, or hang on `"Please wait for the User Profile Service"`?
2. **Other services:** Are websites / Plesk still reachable, or is the entire server down?
3. **Recent changes:** Did Windows Update reboot the server, did someone change firewall rules or the RDP port, or did a 120-day RDS grace period expire?

## Decision tree

Follow `windows-hosting/shared/correlation.md`:

1. **Console shows UEFI shell, Windows Recovery, BSOD, or blank/no response:**
   - Hardware or boot failure. Fire `on_stop_point` → escalate via `sre/templates/escalation.md` (Data-Centre / L3).
2. **`qwinsta` shows 2 `Disc` (disconnected) admin sessions and no RDS licensing role:**
   - Classic **2-session Admin RDP limit**. Open [`guides/rds/guide.md`](../../guides/rds/guide.md) and log off a stale disconnected session (after confirming with the owner/team).
3. **Error says `"no RD Licensing servers available"` or disconnects every 60 minutes:**
   - Expired **120-day RDS grace period** or misconfigured RD Licensing mode/CALs. Open [`guides/rds/guide.md`](../../guides/rds/guide.md).
4. **`C:\` free space is `< 500 MB` (or `0 GB`) or console hangs on `"Please wait for the User Profile Service"`:**
   - Full `C:\` drive or hung profile service. Open [`guides/performance/guide.md`](../../guides/performance/guide.md) and route to [`playbooks/alerts/server-slow.md`](../alerts/server-slow.md).
5. **`TermService` is stopped or the configured RDP port (`3389` by default) is not listening / blocked by Windows Firewall:**
   - Check `Get-NetFirewallRule -DisplayGroup 'Remote Desktop'` and `Get-WinEvent` for `TermService` crashes. Open [`guides/rds/guide.md`](../../guides/rds/guide.md).

## Look-alike traps

- **2-session Admin RDP limit:** Forgotten disconnected sessions look like "RDP is broken" even though `TermService` and firewall are healthy.
- **Expired RDS grace period:** Installing the RDS Session Host role without a licensing server works for 120 days, then suddenly refuses logins.
- **Windows Update reboot / cleanup:** Console stuck on *"Working on updates"* or *"Cleaning up"* for 30–60+ minutes looks like a dead server—do not hard-reset mid-update.
- **Local ISP/office firewall blocking TCP 3389:** Always verify from a second vantage point before touching server firewall rules.

## Fix by profile

Apply only after evidence confirms the exact branch, one change at a time (`on_check` after each step):

### Owner, RDP / VPS Admin or L2 engineer
- `[CHANGE]` Log off a confirmed stale disconnected RDP session ID from `qwinsta` (`logoff <SESSION_ID>`) after confirming no active work/backup is running in that session.
  - **Blast radius:** Ends only that disconnected user session; frees one Admin RDP slot.
  - **Minimum profile:** Owner (RDP/VPS Admin) or L2 engineer
  - **Undo:** User can sign back in via RDP immediately (open unsaved GUI apps in that stale session cannot be recovered).
- `[CHANGE]` Start a confirmed stopped Remote Desktop Services service (`Start-Service TermService`).
  - **Blast radius:** Restores RDP listener without affecting IIS or SQL Server.
  - **Minimum profile:** Owner (RDP/VPS Admin) or L2 engineer
  - **Undo:** `Stop-Service TermService` (only if rollback is required).

### L3 engineer
- `[CHANGE]` Connect using `mstsc /admin` to bypass an expired RDS grace period for emergency maintenance, then configure the valid RD Licensing Server and CAL mode via Server Manager / GPO (backing up registry key `HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server\RCM\GracePeriod` before any licensing repair).
  - **Blast radius:** Restores licensed RDS connections cleanly without disabling NLA or firewall rules.
  - **Minimum profile:** L3 engineer
  - **Undo:** Restore exported `.reg` backup and revert licensing configuration in Server Manager.

## Stop points

Fire `on_stop_point` (`sre/shared/hooks.md`):
- **Owner, Plesk-only (or Managed server):** Stop and draft `windows-hosting/templates/support-request.md` for any RDP service, firewall, licensing, or console issue.
- **Forgotten Administrator password:** Stop—password resets require verified owner approval (`windows-hosting/shared/safety.md`).
- **UEFI/Recovery screen, BSOD, or unreachable console:** Escalate immediately via `sre/templates/escalation.md` (L3 / Data-Centre).
- **Suspected compromise** (unexpected admin account, ransomware lock screen): Run `sre/shared/security-stop.md` immediately—do **not** reboot.

## Validate

Fire `on_resolve` (`sre/shared/hooks.md`) once verified:

```powershell
$rdpPort = Get-ItemPropertyValue 'HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp' -Name PortNumber
Test-NetConnection -ComputerName 127.0.0.1 -Port $rdpPort
qwinsta
```

- **Success criteria:** A clean RDP login succeeds over NLA from an authorized client IP without errors or 60-minute disconnects.

## Output

- **Owners:** [`windows-hosting/templates/owner-explanation.md`](../../templates/owner-explanation.md) (+ [`windows-hosting/templates/support-request.md`](../../templates/support-request.md) at stop points and [`sre/templates/owner-customer-notice.md`](../../../sre/templates/owner-customer-notice.md) if customers were affected).
- **L1 / L2 engineer:** [`windows-hosting/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/escalation.md`](../../../sre/templates/escalation.md) if escalating).
- **L3 engineer:** [`windows-hosting/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/rca.md`](../../../sre/templates/rca.md) for P1–P2 or customer-requested RCAs).
