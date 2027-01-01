# Site Slow

Applies to: ticket
Tested on: cPanel 122 / AlmaLinux 9, Plesk Obsidian 18.0 / Ubuntu 24.04, DirectAdmin 1.66 / Rocky Linux 9 (Apache 2.4, PHP-FPM 8.2/8.3, MariaDB 10.6/10.11, CloudLinux 8/9), 2026-11-28
SRE hooks: `on_alert` (if escalated from alert), `on_check` (log checks to timeline), `on_stop_point` (escalation / support request / security stop), `on_resolve` (validate → close / notice / RCA)

## Find your stack

- **Control panel (owner-safe):** Check the panel login (`:2083` cPanel, `:8443` Plesk, `:2222` DirectAdmin). In cPanel open **Server Information** or **MultiPHP Manager** to note PHP version and PHP-FPM status; in Plesk open **PHP Settings**.
- **Over SSH (read-only):**
  ```bash
  cat /etc/os-release | grep -E '^(NAME|VERSION_ID)='
  ls -d /usr/local/cpanel /usr/local/psa /usr/local/directadmin 2>/dev/null
  ss -tlnp | grep -E ':(80|443)\b'
  php -v 2>/dev/null | head -n 1
  ```

## First look: in the control panel

Read-only checks for **Owner, shared hosting** (no root SSH):

- **cPanel:** **Metrics → Resource Usage → Details** (check 24h CPU, EP, PMEM, I/O faults); **Metrics → Errors** (look for `503`, `504`, `508`, `max_children`, timeouts); **File Manager → `public_html/error_log`**.
- **Plesk:** **Websites & Domains → Logs** (`502`/`503`/`504`, `upstream timed out`, PHP warnings) and **Statistics / Resource Usage**.
- **DirectAdmin:** **Site Summary / Statistics / Logs → Apache Error Log** and **Resource Usage** (if CloudLinux is present).
- **Generic fallback:** Look for **Errors**, **Logs**, **Metrics**, or **Resource Usage**, and compare loading a static file (`/robots.txt`) against a dynamic page in an incognito window.

## First look: over SSH

Run read-only checks first (`on_check`: append findings to `sre/templates/incident-timeline.md` if an SRE incident is active):

```bash
curl -o /dev/null -sS -w "dns:%{time_namelookup}s connect:%{time_connect}s tls:%{time_appconnect}s ttfb:%{time_starttransfer}s total:%{time_total}s code:%{http_code}\n" https://example.com/
uptime && vmstat 1 5 && free -h
which lveinfo >/dev/null 2>&1 && lveinfo --period=1h --by-fault=any --limit=10 --display-username
ps -eo comm,%cpu,%mem --sort=-%cpu | head -n 15
mysqladmin --verbose processlist 2>/dev/null | head -n 25
```

**Normal baseline:** Static TTFB `< 0.15s`; dynamic TTFB `< 0.8s`; `vmstat` `wa < 10%`, `si/so = 0`; `lveinfo` `0` faults; `mysqladmin processlist` mostly `Sleep` and few queries `> 2s`.

## Follow-up questions

1. **Scope:** One URL/site slow (e.g., `/checkout`), or all sites on the server?
2. **Static vs. dynamic:** Does `/robots.txt` load fast while PHP pages lag?
3. **Timing / recent changes:** Started suddenly after a plugin/theme/panel update, deploy, or backup window, or gradual?
4. **CDN / proxy:** Is the site behind Cloudflare or another proxy? (Test origin directly.)

## Decision tree

Follow `linux-hosting/shared/correlation.md`—fix the deepest saturated layer:

1. **TTFB `< 0.5s` but total page load `> 4s`:** Server is healthy; bottleneck is front-end assets, third-party scripts, or CDN.
2. **`lveinfo` or panel Resource Usage shows non-zero `EPf`, `CPUf`, `PMEMf`, or `IOf`:** Account is hitting CloudLinux LVE caps. Open [`guides/cloudlinux/guide.md`](../../guides/cloudlinux/guide.md).
3. **`vmstat` shows `%wa > 20%` or active swap (`si/so > 0`):** Server-wide disk/memory pressure. Route to [`playbooks/alerts/high-load.md`](../alerts/high-load.md).
4. **PHP-FPM log shows `server reached max_children setting`:**
   - Check `mysqladmin processlist` first: if queries are `Locked`, `Waiting for table level lock`, or `> 5s` → root cause is MariaDB. Open [`guides/mariadb/guide.md`](../../guides/mariadb/guide.md).
   - If PHP slowlog shows `curl_exec` / external API hangs → fix the hanging plugin/API call, not PHP-FPM.
   - If legitimate traffic exceeds pool cap and RAM has `>= 30%` headroom → open [`guides/php-fpm/guide.md`](../../guides/php-fpm/guide.md).
5. **Apache log shows `MaxRequestWorkers` reached or static files are slow:** Open [`guides/apache/guide.md`](../../guides/apache/guide.md).

## Look-alike traps

- **Scheduled backup windows** (`pkgacct`, JetBackup, Plesk backups) spiking disk `%wa`.
- **CloudLinux LVE throttling** making one account crawl or return `508`/`503` while server load is `< 1.0`.
- **Blindly raising `pm.max_children`** when workers are stuck on MariaDB locks (causes OOM).
- **Cached CDN/browser errors** (Cloudflare 522/524) masking a recovered origin.
- **Monitoring false positives** (single-region probe or firewall blocking monitor IP).

## Fix by profile

Apply only after evidence confirms the branch, one change at a time (`on_check` after each change):

### Owner, shared hosting
- `[CHANGE]` Temporarily disable a newly added/misbehaving plugin via CMS dashboard or File Manager (rename `plugin-name` → `plugin-name.disabled`).
  - **Blast radius:** Affects only that plugin's feature on this site.
  - **Minimum profile:** Owner, shared hosting
  - **Undo:** Rename `plugin-name.disabled` back to `plugin-name`.

### Owner, VPS or dedicated / L2 engineer
- `[CHANGE]` Temporarily block a confirmed abusive non-CDN IP hammering `/wp-login.php` or `/xmlrpc.php` (`csf -td 203.0.113.45 3600 "wp-login flood"`).
  - **Blast radius:** Blocks only that single IP for 1 hour (verify `mod_remoteip` first).
  - **Minimum profile:** Owner (VPS/dedicated) or L2 engineer
  - **Undo:** `csf -tr 203.0.113.45`
- `[CHANGE]` Gracefully reload PHP-FPM after an upstream hang is cleared (`systemctl reload ea-php82-php-fpm` or panel equivalent).
  - **Blast radius:** Brief graceful worker recycle for that PHP version.
  - **Minimum profile:** Owner (VPS/dedicated) or L2 engineer
  - **Undo:** Non-destructive reload; if config fails, restore timestamped backup and `systemctl restart <unit>`.

### L3 engineer
- `[CHANGE]` Back up the pool/panel config with a timestamp, raise `pm.max_children` conservatively (+25–50%) only when RAM headroom `>= 30%` via the panel's persistent config (e.g., `/var/cpanel/userdata/<user>/<domain>.php-fpm.yaml` + `/scripts/php_fpm_config --rebuild` on cPanel, or Plesk/DirectAdmin panel config), test syntax with the panel's `php-fpm -t` binary (see [`guides/php-fpm/guide.md`](../../guides/php-fpm/guide.md)), and reload.
  - **Blast radius:** Raises max memory footprint for that domain pool.
  - **Minimum profile:** L3 engineer
  - **Undo:** `cp -a <config.bak.TIMESTAMP> <config>` (rebuild panel config if applicable) and `systemctl reload <php-fpm-unit>`
- `[CHANGE]` Temporarily enable MariaDB slow query logging (`SET GLOBAL slow_query_log = 'ON'; SET GLOBAL long_query_time = 2;`) to capture offending queries. *(Note: `SET GLOBAL long_query_time` applies only to **new** connections; already-open persistent connections keep their previous session threshold, often the default `10`s.)*
  - **Blast radius:** Minor disk write overhead for queries `> 2s` on new connections.
  - **Minimum profile:** L3 engineer
  - **Undo:** `SET GLOBAL slow_query_log = 'OFF';` *(restore prior `long_query_time` if you recorded a non-default value).*

## Stop points

Fire `on_stop_point` (`sre/shared/hooks.md`):
- **Suspected compromise** (unknown root processes, web shell, outbound abuse) → immediately run `sre/shared/security-stop.md`.
- **Owner, shared hosting:** Stop and draft `linux-hosting/templates/support-request.md` for LVE faults, `max_children`, MariaDB locks, or server-wide I/O.
- **Owner, VPS/dedicated:** Stop before editing `my.cnf`, running DB repairs, or broad firewall edits.
- **L1 / L2 engineer:** Escalate via `sre/templates/escalation.md` when read-only triage finishes (L1) or when L3 config/DB tuning is needed (L2).

## Validate

Fire `on_resolve` (`sre/shared/hooks.md`) once checks pass:

```bash
for i in 1 2 3; do
  curl -o /dev/null -sS -w "run$i ttfb:%{time_starttransfer}s total:%{time_total}s code:%{http_code}\n" https://example.com/
done
```

- **Success criteria:** Dynamic TTFB `< 0.8s`, HTTP `200`, no new `max_children` or LVE faults for 5–10 minutes.
- **Owner validation:** Reload in incognito and confirm panel Resource Usage / Errors stop climbing.

## Output

- **Owners:** [`linux-hosting/templates/owner-explanation.md`](../../templates/owner-explanation.md) (+ [`linux-hosting/templates/support-request.md`](../../templates/support-request.md) at stop points and [`sre/templates/owner-customer-notice.md`](../../../sre/templates/owner-customer-notice.md) if customers were affected).
- **L1 / L2 engineer:** [`linux-hosting/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/escalation.md`](../../../sre/templates/escalation.md) if escalating).
- **L3 engineer:** [`linux-hosting/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/rca.md`](../../../sre/templates/rca.md) for P1–P2 or customer-requested RCAs).
