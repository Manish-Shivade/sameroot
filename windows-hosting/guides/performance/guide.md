# Windows Performance, Disk & DNS Triage

Based on: Windows Server 2019 / 2022 / 2025   Updated: 2026-11-28

## Identity

| Attribute | GUI Tools (Admin RDP / Console) | Fast PowerShell Equivalents (Read-Only) |
| --- | --- | --- |
| **OS Version** | `winver` | `Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion' \| Select ProductName, DisplayVersion, CurrentBuild` |
| **CPU / RAM / Disk** | Task Manager, Resource Monitor (`resmon`), Performance Monitor (`perfmon`) | `Get-Process`, `Get-CimInstance Win32_OperatingSystem`, `Get-PSDrive` |
| **Event Logs** | Event Viewer (`eventvwr.msc`) | `Get-WinEvent` (never deprecated `Get-EventLog`) |
| **Windows Update** | Settings → Update History | `Get-HotFix` + `Get-WinEvent -LogName 'Microsoft-Windows-WindowsUpdateClient/Operational'` |
| **DNS Server** | DNS Manager (`dnsmgmt.msc`) | `Get-DnsServerRecursion`, `Get-DnsServerDiagnostics` |

## Health checks

| Check | Command (read-only PowerShell) | Expected normal output |
| --- | --- | --- |
| **Top CPU & RAM processes** | `Get-Process \| Sort-Object WorkingSet64 -Descending \| Select -First 10 Name, Id, @{N='RAM_MB';E={[math]::Round($_.WorkingSet64/1MB,1)}}, CPU` | Balanced RAM; no single `sqlservr` or `dns` starving OS |
| **Disk free space (`C:\` check)** | `Get-PSDrive -PSProvider FileSystem \| Where-Object {$_.Used -ne $null} \| Select Name, @{N='FreeGB';E={[math]::Round($_.Free/1GB,2)}}` | `> 10 GB` (or `> 15%`) free on `C:\` |
| **Open DNS recursion check** | `Get-DnsServerRecursion -ErrorAction SilentlyContinue` | `Enable : False` on public authoritative-only hosting DNS servers |
| **Recent critical system events** | `Get-WinEvent -FilterHashtable @{LogName='System'; Level=1,2} -MaxEvents 15 \| Select TimeCreated, ProviderName, Id, Message` | No unexpected bugchecks (`41`/`1001`), disk I/O errors (`7`/`51`/`153`), or OOM crashes |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` & profile rules) |
| --- | --- | --- |
| `dns.exe` grows until server freezes | **Open DNS recursion abuse** on a public Windows hosting server | Disable recursion (`Set-DnsServerRecursion -Enable $false`, L3) and on `<= 4 GB` hosts tune DNS socket pool; then verify IIS App Pools and mail services |
| `C:\` drive hits `0 GB` free | Unrotated IIS logs (`C:\inetpub\logs\LogFiles\`), SQL `.ldf` bloat, `C:\Windows\Logs\CBS\`, or Hyper-V `.avhdx` checkpoints | Clean safely per component (use `DISM /Online /Cleanup-Image /StartComponentCleanup` for `WinSxS`; never delete `WinSxS` or `.ldf` manually) |
| High CPU/disk during maintenance hours | `TiWorker.exe` (Windows Update cleanup) or `MsMpEng.exe` (Defender scan) | Confirm via `Get-WinEvent` before assuming hang or rebooting mid-update |

## Pain points

- **Avoid `Get-ComputerInfo` and `Get-WindowsUpdateLog` during active outages:** Both can hang or take minutes on a stressed server.
- **After ANY memory exhaustion event (SQL or DNS):** Always inspect IIS App Pools (`Get-ChildItem IIS:\AppPools`) and mail services—Rapid-Fail Protection frequently leaves sites returning `503` even after memory recovers.

## Version notes

- **Windows Server 2022/2025:** Cumulative update cleanup via `TiWorker.exe` can legitimately run for 30–60+ minutes post-reboot; check `Microsoft-Windows-WindowsUpdateClient/Operational` before declaring a hang.

## References

- Microsoft Windows Server Performance Troubleshooting: https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/performance-overview
- Microsoft DISM Component Store Cleanup: https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/clean-up-the-winsxs-folder
