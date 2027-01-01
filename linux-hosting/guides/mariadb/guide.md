# MariaDB / MySQL

Based on: MariaDB 10.6 / 10.11   Updated: 2026-11-28

## Identity

| Attribute | cPanel (RHEL/AlmaLinux/Rocky) | Plesk (RHEL / Debian) | DirectAdmin (RHEL / Debian) |
| --- | --- | --- | --- |
| **Systemd unit** | `mariadb` (alias `mysql`) | `mariadb` | `mariadb` |
| **Main config** | `/etc/my.cnf` and `/etc/my.cnf.d/` | `/etc/my.cnf` (RHEL) / `/etc/mysql/mariadb.conf.d/` (Debian) | `/etc/my.cnf` |
| **Error log** | `/var/log/mysqld.log` or `/var/lib/mysql/<host>.err` | `/var/log/mariadb/mariadb.log` or `/var/log/mysql/error.log` | `/var/lib/mysql/<host>.err` |
| **Data directory** | `/var/lib/mysql/` | `/var/lib/mysql/` | `/var/lib/mysql/` |
| **Run user** | `mysql` | `mysql` | `mysql` |

## Health checks

| Check | Command (read-only) | Expected normal output |
| --- | --- | --- |
| **Active queries & locks** | `mysql -e "SHOW FULL PROCESSLIST;"` | Few active queries; no pileup in `Locked` or `Waiting for table metadata lock` |
| **Connection usage** | `mysql -e "SHOW GLOBAL STATUS LIKE 'Max_used_connections'; SHOW VARIABLES LIKE 'max_connections';"` | `Max_used_connections` comfortably below `80%` of `max_connections` |
| **InnoDB buffer pool** | `mysql -e "SHOW VARIABLES LIKE 'innodb_buffer_pool_size'; SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_reads';"` | Buffer pool sized appropriately for working set; low disk read churn |
| **Slow query status** | `mysql -e "SHOW GLOBAL VARIABLES LIKE 'slow_query_log%'; SHOW GLOBAL VARIABLES LIKE 'long_query_time';"` *(shows server-wide defaults for new connections; existing sessions keep their prior `long_query_time`)* | Shows whether slow query log is active, its file path, and the global threshold |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` & profile rules) |
| --- | --- | --- |
| Many queries in `Waiting for table level lock` | Legacy `MyISAM` table locked by a long `SELECT` or `UPDATE` | Identify the blocking query in `SHOW FULL PROCESSLIST`; plan conversion to `InnoDB` (L3) |
| `Too many connections` (Error 1040) | Slow queries holding PHP connections open until `max_connections` fills | Find and clear the slow query bottleneck first—raising `max_connections` alone risks OOM |
| High CPU in `mariadbd` with `Sending data` / `Creating sort index` | Missing index or bloated CMS table (e.g., `wp_options` autoloaded rows, `wp_postmeta`) | Capture query via slow log and inspect with `EXPLAIN` (L3); hand off query/index fix to site developer |

## Pain points

- **Never restart MariaDB during an active backup or table repair:** Check `ps aux | grep -Ei 'mysqldump|mariabackup|myisamchk'` and `SHOW FULL PROCESSLIST` first. Killing a repair or dump can corrupt tables (`shared/safety.md` never-run rule).
- **`wp_options` autoload bloat:** On WordPress hosting, a single unindexed `SELECT` or 20+ MB of `autoload = 'yes'` rows in `wp_options` runs on *every* page load and saturates MariaDB CPU without looking like a single huge query.
- **Connection pileup masks itself as PHP-FPM exhaustion:** When `SHOW FULL PROCESSLIST` has 20+ queries stuck for 10+ seconds, PHP-FPM's `max_children` fills up as a side effect. Fix MariaDB first.

## Version notes

- **MariaDB 10.6+:** `innodb_buffer_pool_instances` is deprecated/removed; InnoDB uses a single pool instance with improved mutex scaling.

## References

- Official MariaDB `SHOW PROCESSLIST` reference: https://mariadb.com/kb/en/show-processlist/
- Official MariaDB Slow Query Log overview: https://mariadb.com/kb/en/slow-query-log-overview/
