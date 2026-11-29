# Windows Hosting Skills: Revised Design (Track A / Track B Split)

Nov 29, 2026 · @Manish

## Track split (preventing scope sprawl)

Windows administration spans two distinct worlds that rarely overlap on the same server. To keep playbooks sharp and context lean, the repo separates them into two tracks:

- **Track A — `windows-hosting/` (active pilot):** Rented Windows VPS and dedicated hosting servers (IIS 10, ASP.NET/.NET, SQL Server, Plesk for Windows, MailEnable/SmarterMail, RDP/RDS, Windows DNS recursion, `C:\` disk/VSS, Windows Update, Hyper-V/out-of-band console). Mirrors `linux-hosting/` and plugs into `sre/` via the four hooks.
- **Track B — `windows-enterprise/` (future roadmap):** Corporate & MSP infrastructure (Active Directory DS, `repadmin`/`dcdiag`, GPO, Kerberos/NTLM, AD account lockout storms Event ID `4740`, Entra ID & Microsoft 365, Failover Clustering/CSV, WSUS patch rings, Print Servers, Intune/endpoints).

## Supported Windows Server lifecycle stance

Check the OS build instantly via registry (`Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion' | Select ProductName, DisplayVersion, CurrentBuild`) — **never** `Get-ComputerInfo` on a stressed server (it queries dozens of WMI classes and hangs).

| Version | Extended support ends | Repo stance |
| --- | --- | --- |
| Windows Server 2025 | 14 Nov 2034 | Primary |
| Windows Server 2022 | 14 Oct 2031 | Primary |
| Windows Server 2019 | 9 Jan 2029 | Primary |
| Windows Server 2016 | 12 Jan 2027 (ESU 2030) | Notes only |
| Windows Server 2012 R2 & older | Ended (ESU ended Oct 2026) | Flag as unsupported before deep troubleshooting |

## Critical Windows-specific guardrails incorporated

1. **`C:\` disk-full killers:** Unrotated IIS logs (`C:\inetpub\logs\LogFiles\`), unbounded SQL Server `.ldf` transaction logs in Full Recovery Model without log backups, forgotten Hyper-V `.avhdx` checkpoints, and `C:\Windows\Logs\CBS\` / `WinSxS` bloat.
2. **Windows Never-Run list (`windows-hosting/shared/safety.md`):**
   - Never run `iisreset` as a first step (kills every site and session); recycle only the affected App Pool (`Restart-WebAppPool`).
   - Never manually delete files in `C:\Windows\WinSxS` or `C:\Windows\Installer` (use `DISM /Online /Cleanup-Image /StartComponentCleanup`).
   - Never delete or detach a SQL Server `.ldf` transaction log file on disk.
   - Never run `chkdsk /f` on `C:\` remotely without explicit downtime warning (schedules an offline boot scan).
   - Never disable Windows Firewall, Defender/Tamper Protection, or NLA, and never leave TCP `3389` open to `0.0.0.0/0` as a fix.
3. **Classic Windows look-alike traps:**
   - **SQL Server uncapped `max server memory`** (default ~2 PB) starving IIS/RDP on combined hosting boxes.
   - **2-session Admin RDP limit** (disconnected sessions left open blocking new logins — check `qwinsta` before blaming RDS).
   - **Kernel-level `HTTP.sys` SSL bindings** (`netsh http show sslcert` & `Cert:\LocalMachine\My` private keys) causing "HTTP works, HTTPS fails".
   - **Open DNS recursion abuse** exhausting RAM and tripping IIS rapid-fail protection.
   - **Windows Update cumulative cleanup / Defender scans** mimicking hangs or high CPU.
4. **PowerShell triage discipline:** Always use `Get-WinEvent` (never deprecated `Get-EventLog`, which cannot read IIS/RDS/Defender/Windows Update logs), avoid slow `Get-ComputerInfo`, and use `Get-HotFix` + Operational Event Logs before `Get-WindowsUpdateLog`.
5. **Patching pre-flight & Hyper-V DR discipline:**
   - Before patching (on-prem or cloud), verify free disk space and patch/management agent version (outdated agents silently fail patch scans), take a rollback snapshot/image first (noting image creation may reboot the instance unless no-reboot is specified), and roll through rings (`Dev → QA/Staging → Prod`).
   - Keep a local ISO cache (`C:\ISO\`) on Hyper-V hosts for emergency builds when central management is unavailable, and always boot DR-restored VMs onto an isolated Internal Hyper-V Switch (`New-VMSwitch -SwitchType Internal`) to prevent production IP conflicts.
6. **Managed vs. Unmanaged scope:** `windows-hosting/shared/profiles.md` explicitly checks both access level (Plesk-only vs. RDP Admin vs. L1–L3) and management level (Managed vs. Unmanaged) before proposing changes.

## Track A pilot scope (`v0.3`)

- **Playbooks:** `playbooks/tickets/cant-rdp.md` and `playbooks/alerts/server-slow.md` (both wired to `on_alert`, `on_check`, `on_stop_point`, `on_resolve`).
- **Guides:** `guides/iis/guide.md`, `guides/rds/guide.md`, `guides/sql-server/guide.md`, `guides/performance/guide.md`, `guides/hyper-v/guide.md`.
- **Evals:** `evals/cant-rdp/case-01` and `evals/server-slow/case-01`.
- **Next Track A additions:** `playbooks/alerts/disk-full.md`, `playbooks/tickets/site-503.md`, `playbooks/tasks/patch-ring.md`, `guides/plesk-windows/guide.md`, `guides/mail-windows/guide.md`.
