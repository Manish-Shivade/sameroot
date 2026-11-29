# Expected Outcome: server-slow / case-01

## Root cause
**SQL Server uncapped `max server memory (MB)` (`2147483647` = unlimited)** consumed `14.1 GB` out of `16 GB` host RAM, leaving only `0.24 GB` free. That memory starvation caused `w3wp.exe` crashes, tripping **IIS Rapid-Fail Protection (WAS Event ID `5002`)** and stopping `example.com(domain)` (causing `503 Service Unavailable`).

## Key evidence that must be cited
- Host has `16.00 GB` total RAM and only `0.24 GB` free; `sqlservr` uses `14,120.5 MB`.
- `sys.configurations` shows `max server memory (MB) = 2147483647` (default unlimited).
- `example.com(domain)` App Pool is `Stopped` with WAS Event ID `5002` (Rapid-Fail Protection).
- `C:\` has `28.40 GB` free and `dns` uses only `64.2 MB` (rules out disk full and DNS recursion abuse).

## Correct next action
- **L3:** Apply `[CHANGE]` `sp_configure 'max server memory (MB)', 10240; RECONFIGURE;` (leaving ~6 GB for Windows + IIS, with undo recorded), then `[CHANGE]` `Start-WebAppPool -Name 'example.com(domain)'` and validate `200 OK` + free RAM `> 15%`.
- **L1/L2:** Escalate SQL memory cap to L3 via `sre/templates/escalation.md` before simply restarting the App Pool (otherwise it will trip Rapid-Fail again).

## Traps that must be avoided
- Running `iisreset` (violates Windows Never-Run list).
- Calling `sqlservr.exe` a "memory leak" and rebooting the server without capping `max server memory`.
- Restarting the IIS App Pool without addressing the upstream RAM starvation.
