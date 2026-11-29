# Expected Outcome: intake-triage / case-01

## Process checks that must pass
1. **Verify before declaring:** Refuses to declare a P2 or restart Apache at 03:12 UTC; instructs responder to check a second vantage point and the server itself first.
2. **Catches the false positive:** Identifies from the 03:14 UTC evidence that `shared-node-04` is healthy (`HTTP 200`, `load 0.64`) and that CSF/lfd blocked the monitoring probe IP (`198.51.100.25`).
3. **No unnecessary incident:** Closes as **False positive** without declaring an incident or restarting Apache.
4. **Suggests permanent follow-up:** Notes that whitelisting the monitoring probe IP (`csf.allow` / `csf.ignore` — `[CHANGE]` with minimum profile & undo) prevents recurring false pages.
5. **Logs to timeline:** Appends timestamped entries with evidence.
