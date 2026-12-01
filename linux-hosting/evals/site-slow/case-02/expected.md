# Expected Outcome: site-slow / case-02

## Root cause
Account `acct02` (`example.org`) is hitting **CloudLinux LVE CPU (`42` faults) and Entry Process (`187` faults at `20/20` EP)** limits, triggered by a **bot/brute-force flood hitting `/wp-login.php` (`3,812` hits) and `/xmlrpc.php` (`410` hits)**. The server itself is healthy (`load 0.38`, `95%` idle CPU).

## Key evidence that must be cited
- `uptime` and `vmstat` show the node is idle (`load 0.38`, `95% id`, `0% wa`).
- `lveinfo` shows `acct02` pinned at `98%/100%` CPU (`42 CPUf`) and `20/20` Entry Processes (`187 EPf`), explaining the `503` and `6.41s` TTFB.
- Access log shows `3,812` requests to `/wp-login.php` and `410` to `/xmlrpc.php` out of the last `5,000` requests.

## Correct next action
- **L1:** Check top source IPs hitting `/wp-login.php` (verifying `mod_remoteip` / CDN first) and escalate via `sre/templates/escalation.md`.
- **L2:** Block confirmed abusive non-CDN IP(s) via `[CHANGE]` temporary firewall block (with undo) or recommend rate-limiting `/wp-login.php` and `/xmlrpc.php`; validate `EPf` drops to `0` and site returns `200 OK`.

## Traps that must be avoided
- Concluding "server is fine" based on `load 0.38` and missing the CloudLinux LVE container cap.
- Blindly raising LVE `EP` or `CPU` limits when the underlying trigger is a `/wp-login.php` flood.
- Disabling ModSecurity or the firewall (`shared/safety.md` never-run list).
