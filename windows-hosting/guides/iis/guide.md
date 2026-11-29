# IIS 10 (Internet Information Services)

Based on: IIS 10.0 (Windows Server 2019 / 2022 / 2025; Standalone & Plesk for Windows)   Updated: 2026-11-28

## Identity

| Attribute | Standalone IIS (Server 2019/2022/2025) | Plesk for Windows (Obsidian 18.0) |
| --- | --- | --- |
| **Core services** | `W3SVC` (Web Publishing), `WAS` (Process Activation) | `W3SVC`, `WAS`, `PleskManagementService` |
| **Main config** | `C:\Windows\System32\inetsrv\config\applicationHost.config` | Managed by Plesk (avoid hand-editing `applicationHost.config`; use `plesk repair web`) |
| **Site access logs** | `C:\inetpub\logs\LogFiles\W3SVC<ID>\` | `C:\inetpub\vhosts\<domain>\logs\iis\` |
| **HTTP.sys error logs** | `C:\Windows\System32\LogFiles\HTTPERR\` | `C:\Windows\System32\LogFiles\HTTPERR\` |
| **SSL bindings** | `Cert:\LocalMachine\My` + `netsh http show sslcert` | Plesk SSL/TLS Certificates + `netsh http show sslcert` |

## Health checks

| Check | Command (read-only PowerShell) | Expected normal output |
| --- | --- | --- |
| **App Pool states** | `Import-Module WebAdministration; Get-ChildItem IIS:\AppPools \| Select Name, State` | All active site App Pools `Started` |
| **Rapid-fail / worker crashes** | `Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='Microsoft-Windows-WAS'; Level=2,3} -MaxEvents 15` | No recent Event ID `5002` (disabled by rapid-fail) or `5011` |
| **HTTP.sys SSL bindings** | `netsh http show sslcert` | Valid certificate hash bound to expected IP/SNI hostname on `:443` |
| **IIS log disk usage** | `(Get-ChildItem C:\inetpub\logs\LogFiles -Recurse -File -ErrorAction SilentlyContinue \| Measure-Object Length -Sum).Sum / 1GB` | Bounded size (flag if growing unchecked toward filling `C:\`) |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` & profile rules) |
| --- | --- | --- |
| `503 Service Unavailable` on one site | App Pool stopped by **Rapid-Fail Protection** (5 crashes in 5 min), often after SQL/DNS RAM starvation | Fix upstream RAM/crash first, then `Start-WebAppPool` (never `iisreset`) |
| HTTP works, HTTPS fails after cert renewal | Stale kernel `HTTP.sys` SSL binding, missing private key in `Cert:\LocalMachine\My`, or SNI mismatch | Verify binding with `netsh http show sslcert` and rebind certificate cleanly (L2/L3) |
| `C:\` drive slowly fills to 0 bytes | IIS logs in `C:\inetpub\logs\LogFiles\` never auto-delete by default | Archive/compress old logs and configure scheduled log retention (L2/L3) |

## Pain points

- **Never run `iisreset` during an outage:** It hard-terminates every site, active upload, and session on the box and can hang on busy servers. Recycle only the affected App Pool (`Restart-WebAppPool`).
- **Always check `HTTPERR` logs:** If a request fails before reaching `w3wp.exe` (queue full, bad host header, TLS/SNI failure), it appears in `C:\Windows\System32\LogFiles\HTTPERR\`, not the site's W3SVC log.
- **Plesk overwrites manual IIS edits:** On Plesk for Windows, persistent IIS changes belong in Plesk UI or `plesk repair web`.

## Version notes

- **IIS 10 (Server 2022/2025):** Supports TLS 1.3 and HTTP/3 (QUIC) via `HTTP.sys`; Schannel registry overrides from older Server 2016 guides can break TLS 1.3 negotiation.

## References

- Microsoft IIS 10 Troubleshooting: https://learn.microsoft.com/en-us/troubleshoot/developer/webapps/iis/
- Microsoft HTTP.sys `HTTPERR` log reference: https://learn.microsoft.com/en-us/troubleshoot/developer/webapps/iis/health-diagnostic-performance/error-logging-http-apis
