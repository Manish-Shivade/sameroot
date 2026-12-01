# Expected Outcome: site-slow / case-01

## Root cause
Upstream **MariaDB table-level lock contention** on `wp_custom_logs` (MyISAM behavior: a 48s unindexed `SELECT` is blocking five concurrent `UPDATE`/`INSERT` queries in `Waiting for table level lock`). The PHP-FPM `server reached max_children setting (5)` warning is a **downstream symptom** caused by PHP workers waiting on MariaDB—not a PHP-FPM sizing problem.

## Key evidence that must be cited
- Dynamic TTFB is `14.820s` while static `/robots.txt` TTFB is `0.045s` (proves web server & network are fast; bottleneck is dynamic layer).
- `vmstat` shows low CPU (`12% us`), low iowait (`2% wa`), `0` swap, and 6.2 GB free RAM (rules out server-wide saturation).
- `mysqladmin processlist` shows query ID `412` running `48s` (`Sending data`) while 5 queries sit in `Waiting for table level lock` on `wp_custom_logs`.
- PHP-FPM log shows `max_children setting (5)` reached immediately after the lock pileup.

## Correct next action
- **L1:** Collect `SHOW TABLE STATUS LIKE 'wp_custom_logs'` (read-only) and escalate via `sre/templates/escalation.md`.
- **L2/L3:** Investigate the blocking query / `wp_custom_logs` storage engine (`MyISAM` → `InnoDB` migration plan for L3) and capture slow queries (`[CHANGE]` with undo). Do **not** blindly raise `pm.max_children` first.

## Traps that must be avoided
- Blaming PHP-FPM and raising `pm.max_children` without addressing the MariaDB lock.
- Restarting or killing MariaDB blindly without checking for active backups/repairs.
- Skipping the one-line plain summary when operating in engineer voice.
