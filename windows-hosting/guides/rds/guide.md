# Remote Desktop Services (RDP / RDS)

Based on: Windows Server 2019 / 2022 / 2025 (Admin RDP & RDS Session Host)   Updated: 2026-11-28

## Identity

| Attribute | Admin Mode RDP (Default VPS/Dedicated) | RDS Session Host (Multi-User Licensed) |
| --- | --- | --- |
| **Core services** | `TermService`, `UmRdpService`, `SessionEnv` | `TermService`, `UmRdpService`, `SessionEnv`, `TermServLicensing` |
| **Default port** | TCP `3389` (often custom port on hardened hosts) | TCP `3389` (or RD Gateway HTTPS `443`) |
| **Primary logs** | `Microsoft-Windows-TerminalServices-LocalSessionManager/Operational` | Above + `Microsoft-Windows-TerminalServices-RemoteConnectionManager/Admin` (Session Host) & `TerminalServices-Licensing/Operational` (License Server) |
| **Session limit** | **2 concurrent admin sessions** max | Governed by installed RDS CALs (120-day grace period without license server) |

## Health checks

| Check | Command (read-only) | Expected normal output |
| --- | --- | --- |
| **Active & disconnected sessions** | `qwinsta` | `< 2` sessions in `Active`/`Disc` on standard Admin RDP servers |
| **RDP listener & port** | `Get-NetTCPConnection -LocalPort (Get-ItemPropertyValue 'HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp' -Name PortNumber) -State Listen` *(checks the configured port, avoiding false negatives on hardened hosts using a custom port)* | State `Listen` owned by `TermService` (`svchost`) |
| **Firewall rule status** | `Get-NetFirewallRule -DisplayGroup 'Remote Desktop' \| Select Name, Enabled, Direction, Action` | Enabled = `True` (scoped to trusted IPs where hardened) |
| **Recent session/licensing events** | `Get-WinEvent -LogName 'Microsoft-Windows-TerminalServices-LocalSessionManager/Operational' -MaxEvents 15` (and `Microsoft-Windows-TerminalServices-RemoteConnectionManager/Admin` for Session Host grace/licensing) | Clean logon/logoff events; no `1128`/`1129` licensing expiry errors |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` & profile rules) |
| --- | --- | --- |
| New admin RDP login refused while server is up | **2-session Admin RDP limit** filled by stale disconnected sessions | Check `qwinsta` via WinRM/console and run `logoff <ID>` on confirmed stale session (L2/Admin) |
| `"No Remote Desktop License Servers available"` / 60-min disconnects | **120-day RDS grace period** expired or CAL mode mismatch | Emergency access via `mstsc /admin`, then configure valid RD Licensing Server & CALs (L3) |
| Console stuck on `"Please wait for the User Profile Service"` | Hung `ProfSvc`, corrupted profile, or `C:\` drive at 0 bytes | Check `C:\` free space first; inspect `Application` log via `Get-WinEvent` |

## Pain points

- **Always try `mstsc /admin` for emergency L3 access** when an RDS licensing error blocks normal logins—it connects to the administrative console session without needing an RDS CAL.
- **Never disable NLA or open TCP `3389` to `0.0.0.0/0` as a quick fix:** Public `3389` without NLA gets brute-forced within minutes and is a primary ransomware entry vector.
- **Always use `Get-WinEvent`:** `Get-EventLog` cannot read `TerminalServices-*` operational/admin logs, and check `TerminalServices-RemoteConnectionManager/Admin` (not `TerminalServices-Licensing/Operational`) for grace-period errors (`1128`/`1129`) on an RD Session Host.

## Version notes

- **Windows Server 2022/2025:** CredSSP encryption oracle remediation requires both client and server to be patched; unpatched older clients fail with a CredSSP error even when credentials are valid.

## References

- Microsoft RDS troubleshooting: https://learn.microsoft.com/en-us/troubleshoot/windows-server/remote/remote-desktop-services-overview
- Microsoft "Cannot connect to RDS — no license server": https://learn.microsoft.com/en-us/troubleshoot/windows-server/remote/cannot-connect-rds-no-license-server
