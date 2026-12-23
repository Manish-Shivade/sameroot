# Cross-Service Correlation (Cause Chains)

Never blame the first service that logs an error or looks slow. Check upstream causes along these chains before proposing a fix.

## Primary cause chains

| Observed symptom | Downstream victim (often blamed) | Check these upstream causes first |
| --- | --- | --- |
| **Site slow / 504 / high TTFB** | Apache / Nginx / LiteSpeed | 1. **CloudLinux LVE limits** (CPU, Entry Processes, I/O faults) throttling the account.<br>2. **PHP-FPM pool exhaustion** (`pm.max_children` hit) queuing requests.<br>3. **MariaDB lock contention or slow queries** holding PHP workers open.<br>4. **Disk I/O saturation** (backups, mail queue storm, swap thrashing) slowing every service. |
| **PHP-FPM `max_children` reached** | PHP-FPM | 1. **MariaDB slow queries / table locks** keeping PHP scripts waiting.<br>2. **External HTTP/API calls** (payment gateway, WP cron, broken webhook) hanging PHP workers.<br>3. **Traffic surge or bot flood** hitting uncached dynamic endpoints (e.g., `wp-login.php`, `xmlrpc.php`, search URLs). |
| **High load average** | CPU / Web server | 1. **High `iowait` (`%wa`)** from disk saturation, RAID rebuild, or backups (load is high even when CPU `%us` is low).<br>2. **Memory exhaustion & swap thrashing** triggering OOM killer or constant page faults.<br>3. **Mail queue flood** (Exim) or runaway cron/backup jobs competing with web traffic. |
| **HTTP check failed / 502 / 503 / 508** | Web server | 1. **Disk or inode 100% full** preventing session/PID/socket writes.<br>2. **OOM killer** terminating `mysqld`, `php-fpm`, or `httpd`.<br>3. **CloudLinux EP limit** returning `508` (default) or `503` for a single account while other accounts stay up. |

## Correlation rule

When two layers show errors at the same timestamp, follow the dependency arrow:
**Network/DNS → Edge/CDN/WAF → Web Server (Apache/Nginx/LiteSpeed) → PHP-FPM / LVE → MariaDB → Disk/CPU/Memory**.
Fix the deepest layer that shows real saturation or errors—not the layer waiting on it.
