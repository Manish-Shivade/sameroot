# CloudLinux LVE

Based on: CloudLinux OS 8 / 9 (LVE Manager)   Updated: 2026-11-28

## Identity

| Attribute | cPanel (CloudLinux 8/9) | Plesk (CloudLinux 8/9) | DirectAdmin (CloudLinux 8/9) |
| --- | --- | --- | --- |
| **Owner UI path** | cPanel → **Metrics → Resource Usage** | Plesk → **Resource Usage** (LVE extension) | DirectAdmin → **Resource Usage** |
| **Admin CLI tools** | `lveinfo`, `lvectl`, `lvetop` | `lveinfo`, `lvectl`, `lvetop` | `lveinfo`, `lvectl`, `lvetop` |
| **Main config** | `/etc/container/ve.cfg` | `/etc/container/ve.cfg` | `/etc/container/ve.cfg` |
| **Stats service** | `lvestats` | `lvestats` | `lvestats` |
| **Kernel module** | `kmodlve` (`lsmod \| grep lve`) | `kmodlve` | `kmodlve` |

## Health checks

| Check | Command (read-only) | Expected normal output |
| --- | --- | --- |
| **Recent faults (all users)** | `lveinfo --period=1h --by-fault=any --limit=10 --display-username` *(without `--display-username` / `-d`, output shows numeric LVE IDs)* | `0` in `CPUf`, `EPf`, `NPROCf`, `PMEMf`, `IOf` columns |
| **Single account history** | `lveinfo --user=<acct> --period=24h --time-unit=1h` | Usage stays below limits; zero faults |
| **Live LVE pressure** | `lvetop` (interactive, `q` to quit) | No account pinned at `100%` CPU or max `EP` |
| **Account limits** | `lvectl list-user \| grep -w <acct>` | Displays configured `SPEED`, `PMEM`, `IO`, `IOPS`, `EP`, `NPROC` |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` & profile rules) |
| --- | --- | --- |
| Site returns intermittent `508 Resource Limit Is Reached` or `503 Service Unavailable` while server load is low | Account hit **Entry Processes (`EPf`)** limit (too many concurrent PHP/CGI requests) | Check access logs for bot flood or slow PHP/DB holding connections open; do not raise EP blindly |
| Site feels sluggish on every dynamic page, no HTTP 500/503 | Account pinned at **CPU (`SPEED`)** or **I/O** limit—CloudLinux throttles rather than killing | Identify CPU/IO-heavy PHP scripts, cron jobs, or plugins; review plan limits if traffic is legitimate |
| PHP fatal `Out of memory` or `500`/`503` spikes | Account hit **Physical Memory (`PMEMf`)** limit | Measure PHP worker RSS, reduce heavy plugins/object cache bloat, or upgrade plan limit |

## Pain points

- **The #1 look-alike trap on shared hosting:** Server-wide `uptime` and `top` can look completely idle (`load 0.40`) while one customer's site is crawling or returning `508`/`503` because only their LVE container is throttled. Always check `lveinfo` on CloudLinux servers.
- **EP faults are usually a symptom, not the root cause:** An `EP` limit of 20 handles plenty of normal traffic when PHP responds in 0.2s—but if MariaDB locks or a hanging plugin stretches response time to 10s, even 3 visitors/sec will exhaust 20 Entry Processes.
- **Shared hosting owners cannot raise LVE limits:** If an owner sees CPU/EP/PMEM/IO faults in cPanel *Resource Usage*, that is a clear stop point to hand off evidence via `templates/support-request.md` while trimming obvious plugin/bot bloat on their side.

## Version notes

- **CloudLinux 8 / 9:** Uses `lvestats` v2 (`lveinfo` reads from SQLite/MySQL stats DB); `SPEED` is expressed as a percentage of one CPU core (e.g., `100%` = 1 core, `200%` = 2 cores).

## References

- CloudLinux LVE limits and faults documentation: https://docs.cloudlinux.com/shared/limits/
- CloudLinux `lveinfo` CLI reference: https://docs.cloudlinux.com/shared/command-line_tools/#lveinfo
