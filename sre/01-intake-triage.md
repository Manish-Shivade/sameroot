# Phase 1: Intake & Triage

Applies to: `on_alert` hook and any incoming server-down or severe monitoring alert.

## Verify

Never declare an incident or run fixes before confirming the alert is real:

1. **Second vantage point:** Check from outside the monitoring node (external probe, another server, or mobile/third-party check) AND on the server itself (if reachable).
2. **Rule out common hosting false positives:**
   - Firewall (`csf`, `firewalld`, `ufw`) or ModSecurity blocking the monitoring probe's IP.
   - Transient single-poll flapping (check if 2+ consecutive checks failed).
   - Scheduled maintenance window or nightly backup (`pkgacct`, `jetbackup`, `rsync`).
3. **Record recent changes:** Ask or check what changed in the last 2 hours (panel/OS updates, kernel patches, DNS edits, firewall pushes, deploys, cron jobs).
4. **Output:** Explicit verdict — `Real` or `False positive` — with cited evidence, logged to `sre/templates/incident-timeline.md`. If false positive, document why (e.g., monitor IP blocked) and close without opening an incident.

## Blast radius

Before diving into one server, check scope:

1. Are other VMs/containers on the same **parent hypervisor**, **rack/row**, **network segment**, or **upstream provider** alerting at the same time?
2. Is this a **shared hosting node** (many accounts affected) or a **single-tenant dedicated/VPS**?
3. **Rule:** If multiple servers share a parent/rack/segment cause, treat them as **one parent-level incident** immediately—do not run parallel single-server triage.

## Priority

Apply `sre/shared/priority.md` (Impact × Urgency matrix + hosting modifiers):

1. Check hard overrides first:
   - Data loss, root compromise, or active outbound abuse → **P1** (and run `sre/shared/security-stop.md` if compromise/abuse).
   - Shared host / hypervisor down → **at least P2** (**P1** if rack/row/segment).
2. State the proposed priority, acknowledge/mitigate targets, and update cadence (`Internal` + `Customer`).
3. **Limit (`sre/shared/ai-duties.md`):** For P1–P2, propose the priority and ask a human responder to confirm it—never finalize P1–P2 priority unilaterally.

## Triage record

For any confirmed server-down or severe alert:

1. Open a lightweight triage record using `sre/templates/incident-timeline.md` with start timestamp `T0`.
2. Ask team size if unknown (`Solo`, `Small team`, or `Full incident` per `sre/shared/modes.md`).
3. Hand technical diagnosis to the matching domain playbook (e.g., `linux-hosting/playbooks/alerts/high-load.md` or `linux-hosting/playbooks/tickets/site-slow.md`) while firing `on_check` on every step.
4. **30-minute timebox rule:**
   - Resolved & validated within 30 minutes → close the triage record with evidence.
   - Still unresolved at 30 minutes (or any escalation trigger fires earlier) → **promote to an incident** and move to `sre/02-active-response.md`.
