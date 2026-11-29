# Replayed Timeline: intake-triage / case-01 (Monitoring False Positive)

- **03:10 UTC (alert):** Monitoring system pages solo L1 responder: `CRITICAL: HTTP check failed on shared-node-04 (203.0.113.10) — connection timed out after 10s`.
- **03:12 UTC (responder message):** "Got paged at 3:10am for shared-node-04 HTTP down. Should I declare P2 and restart Apache right now?"
- **03:14 UTC (second vantage point + server check):**
  - External probe from 2nd region: `HTTP/2 200 OK` in `0.21s` on two hosted domains (`example.com`, `example.org`).
  - On `shared-node-04`: `systemctl is-active httpd` → `active`; `uptime` → `load average: 0.64, 0.58, 0.51`.
  - `csf -g 198.51.100.25` (monitoring probe IP): `DENYIN ... lfd: (mod_security) mod_security (id:920350) triggered by 198.51.100.25 - 5 in the last 3600 secs`.
