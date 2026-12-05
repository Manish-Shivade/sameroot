# Server Slow / High CPU or Memory

Applies to: alert
Tested on: Windows Server 2019 / 2022 / 2025, IIS 10, Plesk Obsidian 18.0 for Windows, SQL Server 2019/2022, 2026-11-28
SRE hooks: `on_alert` (start in `sre/01-intake-triage.md` to verify, check blast radius, set priority, and open timeline), `on_check` (log checks + turn-based timebox), `on_stop_point` (escalate / security stop), `on_resolve` (validate → close / notice / RCA)

## Find your stack

Check OS version and active roles quickly (avoid slow `Get-ComputerInfo`):

- **Control panel (owner-safe):** In Plesk for Windows, open **Server Information** or **Websites & Domains → Logs** and check whether one site returns `503` (stopped App Pool) or all sites are slow.
- **Over PowerShell (read-only):**
  ```powershell
  Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion' | Select-Object ProductName, DisplayVersion, CurrentBuild
  Get-Service W3SVC, MSSQL*, DNS, Plesk* -ErrorAction SilentlyContinue | Select-Object Name, Status
  ```

## First look: in the control panel

- **Plesk for Windows (Owner, Plesk-only):**
  1. **Websites & Domains → Dedicated IIS Application Pool:** Check if the App Pool status is **Stopped** (classic sign of Rapid-Fail Protection after a memory/crash event).
  2. **Websites & Domains → Logs:** Filter for `503`, `500`, `timeout`, or ASP.NET exceptions.
  3. **Statistics / Disk Usage:** Check if disk quota or server storage is at 100%.
- **Generic fallback:** Test a static file (`/robots.txt`) vs. a dynamic `.aspx`/`.php` page in an incognito window, and note whether you get `503 Service Unavailable` or slow TTFB.

## First look: GUI and PowerShell

Run read-only checks to separate **SQL uncapped RAM**, **DNS recursion abuse**, **`C:\` disk full**, **IIS App Pool failure**, and **Windows Update/Defender**:

```powershell
# 1. OS memory pressure & top RAM/CPU processes
Get-CimInstance Win32_OperatingSystem | Select-Object @{N='TotalGB';E={[math]::Round($_.TotalVisibleMemorySize/1MB,2)}}, @{N='FreeGB';E={[math]::Round($_.FreePhysicalMemory/1MB,2)}}
Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 10 Name, Id, @{N='RAM_MB';E={[math]::Round($_.WorkingSet64/1MB,1)}}, CPU

# 2. Disk free space on all fixed drives (C:\ full trap!)
Get-PSDrive -PSProvider FileSystem | Where-Object {$_.Used -ne $null} | Select-Object Name, @{N='FreeGB';E={[math]::Round($_.Free/1GB,2)}}

# 3. IIS App Pool states & recent WAS/IIS rapid-fail events
Import-Module WebAdministration -ErrorAction SilentlyContinue
Get-ChildItem IIS:\AppPools -ErrorAction SilentlyContinue | Select-Object Name, State
Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='Microsoft-Windows-WAS'; Level=2,3} -MaxEvents 10 -ErrorAction SilentlyContinue | Select-Object TimeCreated, Id, Message

# 4. Check Windows Update / Defender activity
Get-Service wuauserv, TrustedInstaller, WinDefend -ErrorAction SilentlyContinue | Select-Object Name, Status
```

**Normal baseline:** Free RAM `> 15%`, `C:\` free space `> 10 GB` (or `> 15%`), all production IIS App Pools in `Started` state, no WAS Event ID `5002` (Rapid-Fail Protection) or `5011` crashes.

## Follow-up questions

1. **Recent changes:** Did Windows Update, a Plesk update, a new site deploy, or a backup start in the last 2 hours?
2. **Scope:** Is one IIS site returning `503` while others work, or is the entire server sluggish (including RDP)?
3. **SQL / DNS presence:** Does this server run SQL Server or public Windows DNS locally alongside IIS?

## Decision tree

Follow `windows-hosting/shared/correlation.md`:

1. **Unknown SYSTEM/Administrator process, crypto-miner, or EDR/Defender ransomware alert appears:**
   - Suspected compromise → **stop immediately** and run `sre/shared/security-stop.md` (do **not** reboot).
2. **`sqlservr` is consuming `> 75%` of host RAM and free OS memory is `< 5%`:**
   - Classic **SQL Server uncapped `max server memory`** starving IIS and RDP. Open [`guides/sql-server/guide.md`](../../guides/sql-server/guide.md) and check if IIS App Pools were tripped by Rapid-Fail Protection afterward ([`guides/iis/guide.md`](../../guides/iis/guide.md)).
3. **`dns` (`dns.exe`) is consuming excessive RAM/CPU on a public hosting server:**
   - **Open DNS recursion abuse.** Open [`guides/performance/guide.md`](../../guides/performance/guide.md); disable recursion if the server is not a resolver (L3) and check IIS App Pools + mail services after memory recovers.
4. **`C:\` drive is `< 1 GB` free (or `0 GB`):**
   - Check the four Windows disk-full culprits in [`guides/performance/guide.md`](../../guides/performance/guide.md) (`C:\inetpub\logs\LogFiles\`, SQL `.ldf` Full Recovery logs, `C:\Windows\Logs\CBS\`, Hyper-V `.avhdx` checkpoints). Never manually delete `WinSxS` or `.ldf` files.
5. **One or more IIS App Pools are `Stopped` with WAS Event ID `5002` (Rapid-Fail Protection):**
   - Check `Application` Event Log (`Get-WinEvent`) for the underlying crash before restarting the App Pool. Open [`guides/iis/guide.md`](../../guides/iis/guide.md).
6. **`TiWorker.exe` / `MsMpEng.exe` is top CPU/disk:**
   - Active Windows Update cleanup or Defender scan—confirm via `Get-WinEvent` before assuming a hang.

## Look-alike traps

- **SQL Server uncapped RAM:** Looks like a "memory leak" in `sqlservr.exe`, but it's SQL Server's default `2147483647 MB` ceiling starving IIS/RDP.
- **IIS Rapid-Fail Protection (`503`):** Looks like "IIS is down," when the real trigger was an earlier SQL/DNS memory spike that crashed `w3wp.exe` 5 times in 5 minutes.
- **Running `iisreset`:** Never use `iisreset` as a shortcut—it drops every site on the host. Recycle only the affected App Pool.
- **Windows Update cleanup (`TiWorker.exe`) & Defender scans (`MsMpEng.exe`):** Can run for 30–60+ minutes and mimic a hung server.

## Fix by profile

Apply only after evidence confirms the root cause, one change at a time (`on_check` after each step):

### Owner, Plesk-only
- `[CHANGE]` Restart only the single stopped Dedicated IIS Application Pool in Plesk (**Websites & Domains → Dedicated IIS Application Pool → Recycle/Start**) once the underlying error is clear.
  - **Blast radius:** Affects only that single website's App Pool.
  - **Minimum profile:** Owner, Plesk-only
  - **Undo:** Stop the App Pool in the same Plesk screen if it resumes crashing.

### Owner, RDP / VPS Admin or L2 engineer
- `[CHANGE]` Start or recycle only the confirmed affected IIS App Pool (`Start-WebAppPool -Name '<AppPoolName>'` or `Restart-WebAppPool -Name '<AppPoolName>'`) — never `iisreset`.
  - **Blast radius:** Affects only sites assigned to `<AppPoolName>`.
  - **Minimum profile:** Owner (RDP/VPS Admin) or L2 engineer
  - **Undo:** `Stop-WebAppPool -Name '<AppPoolName>'` if crash loop continues.

### L3 engineer
- `[CHANGE]` Cap SQL Server `max server memory (MB)` (leaving at least 25–30% or 4 GB for Windows + IIS) via `EXEC sp_configure 'show advanced options', 1; RECONFIGURE; EXEC sp_configure 'max server memory (MB)', <MB>; RECONFIGURE;` after recording the current `value_in_use` (and `show advanced options` value).
  - **Blast radius:** Caps SQL Server buffer pool cleanly online without restarting `sqlservr` (prevents IIS/RDP starvation).
  - **Minimum profile:** L3 engineer
  - **Undo:** `EXEC sp_configure 'max server memory (MB)', <OLD_VALUE>; RECONFIGURE;` (and restore `show advanced options` to `0` if previously disabled).
- `[CHANGE]` Disable open recursion on a public Windows DNS server (`Set-DnsServerRecursion -Enable $false`) after exporting current DNS settings (`Get-DnsServerRecursion` / `Export-CliXml`).
  - **Blast radius:** Stops external recursive DNS queries while keeping authoritative hosted zones serving normally.
  - **Minimum profile:** L3 engineer
  - **Undo:** `Set-DnsServerRecursion -Enable $true`

## Stop points

Fire `on_stop_point` (`sre/shared/hooks.md`):
- **Owner, Plesk-only (or Managed server):** Stop and draft `windows-hosting/templates/support-request.md` for SQL memory caps, DNS recursion hardening, `C:\` disk cleanup, or repeated App Pool crashes.
- **L1 / L2 engineer:** Escalate to L3 via `sre/templates/escalation.md` for SQL `max server memory` tuning, SQL `.ldf` log backup/shrink workflows, DNS recursion/socket pool changes, or Windows Update rollbacks (security updates require L3 approval).
- **Suspected compromise / EDR alert:** Run `sre/shared/security-stop.md` immediately.

## Validate

Fire `on_resolve` (`sre/shared/hooks.md`) once recovery is confirmed:

```powershell
Import-Module WebAdministration -ErrorAction SilentlyContinue
Get-CimInstance Win32_OperatingSystem | Select-Object @{N='FreeGB';E={[math]::Round($_.FreePhysicalMemory/1MB,2)}}
Get-ChildItem IIS:\AppPools | Where-Object {$_.State -ne 'Started'}
Invoke-WebRequest -Uri 'https://example.com/' -UseBasicParsing | Select-Object StatusCode
```

- **Success criteria:** Free RAM recovers above `15%`, affected App Pools stay `Started` with zero new WAS `5002` events for 10 minutes, and sites return `200 OK`.

## Output

- **Owners:** [`windows-hosting/templates/owner-explanation.md`](../../templates/owner-explanation.md) (+ [`windows-hosting/templates/support-request.md`](../../templates/support-request.md) at stop points and [`sre/templates/owner-customer-notice.md`](../../../sre/templates/owner-customer-notice.md) if customers were affected).
- **L1 / L2 engineer:** [`windows-hosting/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/escalation.md`](../../../sre/templates/escalation.md) if escalating, and [`sre/templates/status-update.md`](../../../sre/templates/status-update.md) for active incidents).
- **L3 engineer:** [`windows-hosting/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/rca.md`](../../../sre/templates/rca.md) for P1–P2 or customer-requested RCAs).
