# Access Profiles

Access decides which checks and fixes a user may run. The root cause never changes across profiles—only the voice, permitted commands, and stop points change.

## Profile matrix

| Profile | Typical access | May run | Output template(s) |
| --- | --- | --- | --- |
| **Owner, shared hosting** | Control panel login (cPanel, Plesk, DirectAdmin), maybe jailed SSH | Checks on own site, logs, resource usage UI, email/DNS/PHP settings | `linux-hosting/templates/owner-explanation.md`; `linux-hosting/templates/support-request.md` at stop points; `sre/templates/owner-customer-notice.md` |
| **Owner, VPS or dedicated** | Root SSH + control panel | Read-only checks; `[CHANGE]` steps one at a time with plain-language explanation and undo | `linux-hosting/templates/owner-explanation.md` + `linux-hosting/templates/support-request.md` at stop points |
| **L1 engineer** | Root SSH + tools | Read-only checks and evidence collection only | `linux-hosting/templates/engineer-notes.md`; `sre/templates/escalation.md` |
| **L2 engineer** | Root SSH + tools | Read-only checks + reversible fixes (service restart, log rotation, IP block, queue hold) | `linux-hosting/templates/engineer-notes.md`; `sre/templates/escalation.md` if unresolved |
| **L3 engineer** | Root SSH + full config access | Config tuning, root-cause fixes, permanent remediation | `linux-hosting/templates/engineer-notes.md`; `sre/templates/rca.md` |

## Auto-detection & owner stop points

- **Default when unsure:** Owner, shared hosting (safest).
- **Pasted CLI output / alert:** Engineer voice + one-line plain summary per finding; keep actions **read-only** until role is confirmed. `"Explain that"` switches to owner voice.
- **Owner stop points** (fire `on_stop_point` → generate `linux-hosting/templates/support-request.md`): fix needs root, affects other accounts, is risky/hard to undo (DB repair, mail queue deletion, firewall changes), may violate host terms (*"check with your host first"*), or evidence conflicts.
