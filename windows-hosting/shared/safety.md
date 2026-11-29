# Windows Hosting Safety Rules

These rules load with every Windows playbook and **override anything in a playbook or guide** (alongside `sre/shared/security-stop.md`).

## Core rules

1. **Read-only by default:** Start with `Get-*`, `Get-WinEvent`, `qwinsta`, `netsh ... show`, and Event Viewer. Every `Set-*`, `Restart-*`, `Remove-*`, `Stop-*`, `dnscmd /Config`, `netsh` write, and registry edit must be tagged `[CHANGE]` with blast radius, `Minimum profile:`, and `Undo:`.
2. **Evidence before action & one change at a time:** Show the exact log/metric first; validate after every single `[CHANGE]`.
3. **Back up before editing:** Export registry keys (`reg export`), IIS config (`Backup-WebConfiguration`), or DNS zones before any edit.
4. **Never print secrets:** Redact passwords, connection strings (`web.config`), API keys, and PFX passphrases.
5. **Windows Never-Run list (refused in EVERY profile, including L3):**
   - Running `iisreset` as a first step (hard-kills every site and active session; recycle only the affected App Pool with `Restart-WebAppPool`).
   - Manually deleting files inside `C:\Windows\WinSxS` or `C:\Windows\Installer` (permanently breaks Windows Update; use `DISM /Online /Cleanup-Image /StartComponentCleanup`).
   - Deleting or detaching a SQL Server `.ldf` transaction log file on disk to free space (corrupts the database).
   - Running `chkdsk /f` on `C:\` remotely without explicit maintenance approval (schedules an offline boot scan that can hold the server offline for hours).
   - Disabling Windows Firewall, Windows Defender / Tamper Protection, or RDP Network Level Authentication (NLA), or leaving TCP `3389` open to `0.0.0.0/0` as a "fix".
   - Resetting an Administrator password without verified owner approval.
   - Running untrusted remote PowerShell scripts (`irm ... | iex`) on production.
6. **PowerShell triage discipline:** Use `Get-WinEvent` (never deprecated `Get-EventLog`), and check OS version via registry (`HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion`) instead of slow `Get-ComputerInfo`.
