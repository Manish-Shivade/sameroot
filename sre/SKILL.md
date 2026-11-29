---
name: sre
description: 24/7 hosting SRE incident wrapper (verify, blast radius, priority, 30-minute triage,
  mitigate, escalate, suppress, communicate, security stop-block, and owner "is it me" path).
  Invoked via the root SKILL.md router and domain hooks.
---

# SRE Phase Router

Called by the root `SKILL.md` for alerts, incidents, or owner "is it me or the host?" checks.

## Always load first (engineers / operators)

Load `sre/shared/incident-timeline.md`, `sre/shared/priority.md`, `sre/shared/security-stop.md`, `sre/shared/modes.md`, `sre/shared/ai-duties.md`, and `sre/shared/hooks.md`.

## Phase routing

1. **Suspected compromise** → `sre/shared/security-stop.md` immediately.
2. **Owner asking "is it me or my host?"** → `sre/owner-is-it-me.md` (skip `priority.md` and `modes.md` unless asked).
3. **New alert or unverified outage (`on_alert`)** → `sre/01-intake-triage.md`.
4. **Confirmed incident needing mitigation, escalation, suppression, or updates (`on_check`, `on_stop_point`)** → `sre/02-active-response.md`.
5. **Shift handover / post-incident (`on_resolve`)** → *(v0.1: summarize open state via timeline; `03-handoff.md` and `04-post-incident.md` follow in v0.2, while `sre/templates/rca.md` is ready for P1–P2 resolutions now).*
