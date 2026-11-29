# Apache HTTP Server

Based on: Apache 2.4 (EasyApache 4 / Plesk / CustomBuild)   Updated: 2026-11-28

## Identity

| Attribute | cPanel (RHEL/AlmaLinux/Rocky) | Plesk (RHEL family) | Plesk (Debian/Ubuntu) | DirectAdmin (RHEL/Debian) |
| --- | --- | --- | --- | --- |
| **Systemd unit** | `httpd` | `httpd` | `apache2` | `httpd` |
| **Main config** | `/etc/apache2/conf/httpd.conf` | `/etc/httpd/conf/httpd.conf` | `/etc/apache2/apache2.conf` | `/etc/httpd/conf/httpd.conf` |
| **Global error log** | `/etc/apache2/logs/error_log` | `/var/log/httpd/error_log` | `/var/log/apache2/error.log` | `/var/log/httpd/error_log` |
| **Domain error log** | `/home/<user>/logs/` or `/etc/apache2/logs/domlogs/` | `/var/www/vhosts/system/<domain>/logs/error_log` | `/var/www/vhosts/system/<domain>/logs/error_log` | `/var/log/httpd/domains/<domain>.error.log` |
| **Run user** | `nobody` | `apache` | `www-data` | `apache` |

## Health checks

| Check | Command (read-only) | Expected normal output |
| --- | --- | --- |
| **Service & MPM** | `apachectl -V \| grep -i mpm` | `Server MPM: event` (preferred with PHP-FPM) or `worker` |
| **Config syntax** | `apachectl -t` | `Syntax OK` |
| **Worker saturation** | `grep -i "MaxRequestWorkers" /etc/apache2/logs/error_log /var/log/httpd/error_log /var/log/apache2/error.log 2>/dev/null \| tail -n 10` | Empty (no recent hits) |
| **Top hitting IPs (last 5k lines)** | `tail -n 5000 <access_log> \| awk '{print $1}' \| sort \| uniq -c \| sort -nr \| head -n 10` | No single non-CDN IP dominating with hundreds/thousands of requests in seconds |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` & profile rules) |
| --- | --- | --- |
| `AH00484: server reached MaxRequestWorkers` | Worker slots full due to slow PHP-FPM/DB upstream or bot flood | Check upstream PHP-FPM/MariaDB first; block abusive IPs or tune MPM `event` limits (L3) |
| `504 Gateway Timeout` / `AH01075: Error dispatching request to` | Backend PHP-FPM pool hung or exhausted | Follow `guides/php-fpm/guide.md` and `guides/mariadb/guide.md` — Apache is only the messenger |
| `500 Internal Server Error` on one site | Broken `.htaccess` syntax or unsupported directive | Inspect domain error log for exact line number in `.htaccess` |

## Pain points

- **Never edit `httpd.conf` directly on cPanel/Plesk/DirectAdmin:** Panel rebuilds overwrite manual edits. Use WHM Apache Configuration includes (`/etc/apache2/conf.d/includes/`), Plesk vhost directives, or DirectAdmin CustomBuild custom templates.
- **MPM `prefork` vs. `event`:** If a server is still on `prefork` with `mod_php`, every static image request holds a full PHP process in RAM. Switching MPM is an L3 maintenance change, not an emergency hotfix.
- **Proxied IPs (Cloudflare / Nginx front-end):** Always check whether `mod_remoteip` is active before blocking the top IP in access logs—blocking a Cloudflare or local Nginx IP (`127.0.0.1`) takes down all sites.

## Version notes

- **Apache 2.4.54+:** Stricter HTTP/2 and proxy timeout handling; `ProxyTimeout` defaults to `Timeout` unless set explicitly, which affects long-running PHP-FPM requests.

## References

- Official Apache 2.4 MPM Event documentation: https://httpd.apache.org/docs/2.4/mod/event.html
- cPanel EasyApache 4 Apache includes documentation: https://docs.cpanel.net/ea4/apache/modify-apache-virtual-hosts-with-include-files/
