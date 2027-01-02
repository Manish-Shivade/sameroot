# High Load

Applies to: alert
Tested on: cPanel 122 / AlmaLinux 9, Plesk Obsidian 18.0 / Ubuntu 24.04, DirectAdmin 1.66 / Rocky Linux 9 (Apache 2.4, PHP-FPM 8.2/8.3, MariaDB 10.6/10.11, CloudLinux 8/9), 2026-11-28
SRE hooks: `on_alert` (start in `sre/01-intake-triage.md` to verify, check blast radius, set priority, and open timeline), `on_check` (log checks + turn-based timebox), `on_stop_point` (escalate / security stop), `on_resolve` (validate → close / notice / RCA)

## Find your stack

- **Control panel (owner-safe):** Shared hosting owners cannot see server-wide load—check **Metrics → Resource Usage** (cPanel) or **Statistics** (Plesk/DirectAdmin) to see if only your account is limited.
- **Over SSH (read-only):**
  ```bash
  nproc && uptime
  cat /etc/os-release | grep -E '^(NAME|VERSION_ID)='
  ls -d /usr/local/cpanel /usr/local/psa /usr/local/directadmin 2>/dev/null
  ```

## First look: in the control panel

- **cPanel / Plesk / DirectAdmin (shared owner):** Check **Resource Usage** for CPU/IO/EP faults and **Errors** for `503`/`504`. If your account shows zero faults while the whole site is slow or timing out, the load is server-wide → stop and use `linux-hosting/templates/support-request.md`.
- **WHM / Plesk Admin (VPS owner with root):** Check **Server Status → Service Status** or **Process Manager** to see whether CPU, memory, or disk I/O is pegged.
- **Generic fallback:** Look for **Server Status**, **Resource Usage**, or **Metrics** in your dashboard and note whether CPU or disk usage is at 100%.

## First look: over SSH

Run read-only checks to classify **CPU-bound vs. I/O-bound vs. Memory/Swap-bound** (`on_check`: append output summary to `sre/templates/incident-timeline.md`):

```bash
# 1. Load vs core count, CPU %us/%sy/%wa, memory & swap churn
nproc && uptime
vmstat 1 5
free -h

# 2. Top CPU and memory consumers + uninterruptible (D-state) processes
ps -eo pid,user,stat,%cpu,%mem,comm --sort=-%cpu | head -n 15
ps -eo pid,user,stat,comm | awk '$3 ~ /D/' | head -n 15

# 3. Check active backups, kernel/OOM/disk errors, and LVE
ps aux | grep -Ei 'pkgacct|jetbackup|rsync|\btar\b|mysqldump|mariabackup' | grep -v grep
dmesg -T | grep -Ei 'oom|killed process|i/o error|nvme|blk_update_request' | tail -n 15
which lveinfo >/dev/null 2>&1 && lveinfo --period=1h --by-fault=any --limit=10 --display-username
```

**Normal baseline:** 1-min load `< nproc`; `vmstat` `wa < 10%`, `si/so = 0`; zero `D`-state pileup; no `oom` or `i/o error` lines in `dmesg`.

## Follow-up questions

1. **Recent changes:** Did a kernel/OS/panel update, cron job, migration, or backup start in the last 2 hours?
2. **Blast radius (`sre/01-intake-triage.md`):** Are sibling nodes on the same hypervisor or storage array also showing high load/iowait?
3. **User impact:** Are hosted sites returning `503`/`504`, or is load high with normal HTTP response times?

## Decision tree

Follow `linux-hosting/shared/correlation.md`:

1. **`dmesg` shows `I/O error` / `blk_update_request` / NVMe errors, or hardware signs appear:**
   - Do **not** tune services. Fire `on_stop_point` immediately → escalate to **L3 / Data-Centre Hardware** via `sre/templates/escalation.md`.
2. **Unknown root process, crypto-miner, or outbound flood appears in `ps` / `ss`:**
   - Suspected compromise → **stop immediately** and run `sre/shared/security-stop.md` (do **not** reboot).
3. **I/O-bound (`vmstat` `wa > 20%` and `D`-state processes piled up):**
   - Check if a backup (`pkgacct`, JetBackup, `rsync`) or MariaDB dump/repair is running—never kill a MariaDB repair/backup.
   - Check disk/swap churn (`free -h`, `vmstat` `si`/`so`). If MariaDB is saturating disk, open [`guides/mariadb/guide.md`](../../guides/mariadb/guide.md).
4. **CPU-bound (`vmstat` `us + sy > 80%`, `wa < 10%`):**
   - If `mariadbd` is top CPU → inspect `mysqladmin --verbose processlist` and open [`guides/mariadb/guide.md`](../../guides/mariadb/guide.md).
   - If `php-fpm` / `httpd` is top CPU → check top hitting IPs/URIs (`wp-login.php`, `xmlrpc.php`, bot crawl) and open [`guides/php-fpm/guide.md`](../../guides/php-fpm/guide.md) or [`guides/apache/guide.md`](../../guides/apache/guide.md).
   - If one CloudLinux account is pegged → open [`guides/cloudlinux/guide.md`](../../guides/cloudlinux/guide.md).
5. **Memory/Swap-bound (`free` exhausted, `si/so > 0`, or OOM killer in `dmesg`):**
   - Measure per-process RSS (`php-fpm`, `mariadbd`, `httpd`) before restarting anything; check if `pm.max_children` or `innodb_buffer_pool_size` is overcommitted.

## Look-alike traps

- **Load average without checking `nproc`:** Load `6.0` on a 16-core host is healthy; load `6.0` on a 2-core VPS is saturated.
- **High load with idle CPU (`%wa` trap):** Load counts `D`-state (disk wait) tasks—blaming CPU or restarting Apache while disk I/O is pegged solves nothing.
- **Scheduled backups:** Nightly `pkgacct` / JetBackup jobs predictably spike load and `%wa`.
- **Single-account CloudLinux spike vs. node-wide spike:** Always check `lveinfo` on shared servers.

## Fix by profile

Apply only after evidence confirms the cause, one change at a time (`on_check` after each step):

### Owner, VPS or dedicated / L2 engineer
- `[CHANGE]` Lower priority of a confirmed runaway non-database backup/archive job (`renice -n 19 -p <PID>` and `ionice -c 3 -p <PID>`).
  - **Blast radius:** Slows only that single backup process so web traffic recovers.
  - **Minimum profile:** Owner (VPS/dedicated) or L2 engineer
  - **Undo:** `renice -n 0 -p <PID> && ionice -c 2 -n 4 -p <PID>`
- `[CHANGE]` Temporarily block a confirmed abusive non-CDN IP causing a `php-fpm`/`httpd` CPU flood (`csf -td 203.0.113.45 3600 "http cpu flood"`).
  - **Blast radius:** Blocks only that single IP for 1 hour (verify `mod_remoteip` first).
  - **Minimum profile:** Owner (VPS/dedicated) or L2 engineer
  - **Undo:** `csf -tr 203.0.113.45`

### L3 engineer
- `[CHANGE]` Back up config with a timestamp and right-size overcommitted `pm.max_children` or `MaxRequestWorkers` via the panel's persistent config/includes (cPanel userdata/WHM includes, Plesk vhost directives, or DirectAdmin CustomBuild) when OOM/swap thrashing is proven, test syntax (panel `php-fpm -t` binary per [`guides/php-fpm/guide.md`](../../guides/php-fpm/guide.md) or `apachectl -t`), and reload.
  - **Blast radius:** Caps peak worker concurrency to keep host within physical RAM.
  - **Minimum profile:** L3 engineer
  - **Undo:** Restore timestamped backup (`cp -a <conf.bak.TIMESTAMP> <conf>`), rebuild panel config if applicable, and reload the service unit.

## Stop points

Fire `on_stop_point` (`sre/shared/hooks.md`):
- **Owner, shared hosting:** Stop immediately and send `linux-hosting/templates/support-request.md`—shared owners cannot fix node-wide load.
- **Hardware/storage errors (`I/O error`, `nvme` faults) or lost SSH/console:** Escalate immediately to **L3 / Data-Centre Hardware** via `sre/templates/escalation.md`.
- **30-minute triage timebox expired or security-update rollback needed:** Escalate to L3 via `sre/templates/escalation.md`.
- **Suspected compromise:** Run `sre/shared/security-stop.md` immediately.

## Validate

Fire `on_resolve` (`sre/shared/hooks.md`) once recovery is confirmed:

```bash
uptime && vmstat 1 5
curl -o /dev/null -sS -w "ttfb:%{time_starttransfer}s code:%{http_code}\n" https://example.com/
```

- **Success criteria:** 1-min load trending below `nproc`, `vmstat` `wa < 10%` and `si/so = 0` for 5+ minutes, and hosted sites returning `200 OK` within `< 0.8s`.

## Output

- **Owners:** [`linux-hosting/templates/owner-explanation.md`](../../templates/owner-explanation.md) (+ [`linux-hosting/templates/support-request.md`](../../templates/support-request.md) at stop points).
- **L1 / L2 engineer:** [`linux-hosting/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/escalation.md`](../../../sre/templates/escalation.md) if escalating, and [`sre/templates/status-update.md`](../../../sre/templates/status-update.md) for active incidents).
- **L3 engineer:** [`linux-hosting/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/rca.md`](../../../sre/templates/rca.md) for P1–P2 or customer-requested RCAs).
