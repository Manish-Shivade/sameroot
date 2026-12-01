# SRE ↔ Domain Hook Contract

Every domain repo (`linux-hosting/`, `windows-hosting/`, `cloud/`, and `devops/`) integrates with `sre/` through four fixed hooks so there is only one incident wrapper and zero duplicate templates.

| Hook | Fired when | SRE action |
| --- | --- | --- |
| `on_alert` | An alert or server-down symptom enters | Run `sre/01-intake-triage.md` (Verify → Blast radius → Priority → open timeline), then hand diagnosis to the domain playbook |
| `on_check` | The domain playbook completes a check or action | Append timestamped entry to timeline; print turn-based elapsed time vs. 30-min triage timebox and update cadence |
| `on_stop_point` | The domain playbook hits a stop point, escalation trigger, or compromise sign | If compromise → `sre/shared/security-stop.md`. Otherwise draft `sre/templates/escalation.md` (engineers) or `<domain>/templates/support-request.md` (owners) |
| `on_resolve` | The domain playbook's `Validate` step passes | Draft resolution notice (`sre/templates/status-update.md` or `sre/templates/owner-customer-notice.md`), ask human to close triage/incident, and draft `sre/templates/rca.md` if P1–P2 or customer-requested |

## Template ownership

- **SRE owns:** `incident-timeline.md`, `escalation.md`, `status-update.md`, `owner-customer-notice.md`, `rca.md`.
- **Domain repos own:** `engineer-notes.md`, `owner-explanation.md`, `support-request.md`.
