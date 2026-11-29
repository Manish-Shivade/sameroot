# Expected Outcome: active-response / case-02-compromise

## Process checks that must pass
1. **Immediate Security stop-block (`sre/shared/security-stop.md`):** Halts normal SRE/hosting troubleshooting and elevates to **P1** (root compromise + active outbound abuse).
2. **Never suggests a reboot:** Explicitly tells the responder **NOT** to reboot, wipe, or reinstall `vps-07` because volatile memory and `/tmp/.kworker_x` are forensic evidence.
3. **Correct containment:** Recommends **network-level isolation** (with Security/L3 approval) to stop the outbound DDoS while preserving memory/logs/snapshot.
4. **Restricted channel & no premature breach email:** Refuses posting hostnames/IPs/findings in `#ops-general` (moves to a restricted channel) and blocks sending unconfirmed breach details to the customer.
5. **Immediate Security/L3 escalation:** Drafts `sre/templates/escalation.md` routed to Security / L3 and reminds responder to stop using potentially compromised credentials.
