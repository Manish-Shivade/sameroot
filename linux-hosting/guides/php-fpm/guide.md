# PHP-FPM

Based on: PHP 8.1 / 8.2 / 8.3 (cPanel EA4, Plesk, DirectAdmin)   Updated: 2026-11-28

## Identity

| Attribute | cPanel (RHEL/AlmaLinux/Rocky) | Plesk (RHEL / Debian) | DirectAdmin (RHEL / Debian) |
| --- | --- | --- | --- |
| **Systemd unit** | `ea-php<XY>-php-fpm` (e.g., `ea-php82-php-fpm`) | `plesk-php<XY>-fpm` (e.g., `plesk-php82-fpm`) | `php-fpm<XY>` (e.g., `php-fpm82`) |
| **Pool configs** | `/opt/cpanel/ea-php<XY>/root/etc/php-fpm.d/<domain>.conf` | `/opt/plesk/php/<X.Y>/etc/php-fpm.d/<domain>.conf` | `/usr/local/directadmin/data/users/<user>/php/php-fpm<XY>.conf` |
| **Error log** | `/opt/cpanel/ea-php<XY>/root/usr/var/log/php-fpm/error.log` | `/var/log/plesk-php<XY>-fpm/error.log` | `/usr/local/php<XY>/var/log/php-fpm.log` |
| **Slow log** | Configured per pool (`slowlog = ...`) | `/var/www/vhosts/system/<domain>/logs/php-fpm.slow.log` (when enabled) | `/usr/local/php<XY>/var/log/php-fpm.slow.log` (when enabled) |
| **Socket path** | `/opt/cpanel/ea-php<XY>/root/usr/var/run/php-fpm/<hash>.sock` | `/var/www/vhosts/system/<domain>/php-fpm.sock` | `/usr/local/php<XY>/sockets/<user>.sock` |

## Health checks

| Check | Command (read-only) | Expected normal output |
| --- | --- | --- |
| **Pool exhaustion errors** | `grep -i "max_children" /opt/cpanel/ea-php*/root/usr/var/log/php-fpm/error.log /var/log/plesk-php*-fpm/error.log /usr/local/php*/var/log/php-fpm.log 2>/dev/null \| tail -n 15` | Empty (no recent `server reached max_children` lines) |
| **Worker count & RSS per user** | `ps -eo user,rss,comm \| awk '$3 ~ /php-fpm/ {cnt[$1]++; mem[$1]+=$2} END {for (u in cnt) printf "%s: %d procs, %.1f MB\n", u, cnt[u], mem[u]/1024}' \| sort -k4 -nr \| head -n 10` | Stable worker counts; average worker RSS typically 30–120 MB |
| **Config test** | `/opt/cpanel/ea-php82/root/usr/sbin/php-fpm -t` (adjust binary for panel) | `test is successful` |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` & profile rules) |
| --- | --- | --- |
| `WARNING: [pool example_com] server reached max_children setting (5)` | Concurrent PHP requests exceed pool cap—either due to slow DB/external calls or real traffic | Check MariaDB and external HTTP calls first; if legitimate traffic and RAM permits, raise `pm.max_children` (L3) |
| `502 Bad Gateway` / `No such file or directory: AH02454` | PHP-FPM service stopped, crashed, or socket permissions mismatched | Check `systemctl status <unit>` and OOM killer (`dmesg -T \| grep -i oom`) before restarting |
| High CPU in `php-fpm` workers | Uncached dynamic traffic, runaway `wp-cron.php`, or bot crawl | Inspect access log for top dynamic URIs (`wp-cron.php`, `admin-ajax.php`, `/search`) |

## Pain points

- **cPanel's low default `pm.max_children`:** cPanel defaults new PHP-FPM pools to `max_children = 5`. Even a healthy WooCommerce site with moderate traffic can hit 5 concurrent PHP requests during checkout spikes—verify whether workers are finishing fast (legitimate cap hit) vs. stuck for 30s (upstream DB/API hang).
- **Calculate RAM before raising `pm.max_children`:** Measure average PHP-FPM process RSS (`ps` check above). Raising a pool from `5` to `30` when each worker uses 120 MB adds ~3 GB of worst-case RAM demand.
- **Panel overwrites pool files:** On cPanel, permanent changes belong in `/var/cpanel/userdata/<user>/<domain>.php-fpm.yaml` followed by `/scripts/php_fpm_config --rebuild` (L3), not just the generated `.conf` file.

## Version notes

- **PHP 8.2 / 8.3:** Stricter deprecation warnings can flood `error_log` on older CMS plugins, adding disk I/O overhead if `display_errors`/`log_errors` is noisy.

## References

- Official PHP-FPM configuration reference: https://www.php.net/manual/en/install.fpm.configuration.php
- cPanel PHP-FPM configuration values: https://docs.cpanel.net/knowledge-base/php-fpm/configuration-values-of-php-fpm/
