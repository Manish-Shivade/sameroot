# Priority Model, Modifiers & Update Cadence

Priority = **Impact × Urgency**, then adjust with hosting modifiers.

| Impact \ Urgency | High | Medium | Low |
| --- | --- | --- | --- |
| **High** | P1 | P2 | P3 |
| **Medium** | P2 | P3 | P4 |
| **Low** | P3 | P4 | P5 |

## Hosting modifiers (apply after matrix)

- **Data loss, root compromise, or active outbound abuse:** **P1** regardless of matrix (run `security-stop.md`).
- **Shared host, hypervisor, or node down (many accounts):** At least **P2**; **P1** if a whole rack, row, or network segment.
- **Multiple servers alerting on same parent/rack/segment:** Merge into **one parent-level incident**.
- **Contracted high-priority customer / SLA at risk:** Up one level.
- **Degraded but recovering on its own:** Down one level; keep monitoring.
- **Single site on dedicated server with workaround:** P3–P4.

## Targets & default status update cadence

| Priority | Acknowledge | Mitigate / Resolve | Internal update | Customer update |
| --- | --- | --- | --- | --- |
| **P1** | 10 min | 1–4 h | Every 15–30 min | Every 30 min or state change |
| **P2** | 15 min | 4–8 h | Every 30–60 min | Every 60 min or state change |
| **P3** | 1 h | 1–2 working days | On state change | Daily or state change |
| **P4–P5** | 4 h – 1 bus. day | 3–5 days / Backlog | On resolution | On resolution |
