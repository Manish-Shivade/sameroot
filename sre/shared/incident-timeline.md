# Incident Timeline (Always Loaded)

Every active alert or incident maintains **one running, timestamped record** from the first alert (`T0`) through recovery. It is the single source for status updates, escalations, shift handoffs, and RCAs.

## Rules

1. **Log every event automatically:** `alert`, `check`, `finding`, `action`, `decision`, `escalation`, `update`, `recovery`.
2. **Use UTC timestamps** (`YYYY-MM-DD HH:MM UTC`) and mark who acted (`Human` or `AI`).
3. **Include concrete evidence** (numbers, error lines, command summary)—never vague notes like "checked server".
4. **Redact secrets** (passwords, keys, tokens) before appending.
5. **Single source of truth:** Draft every escalation, handoff, status update, and RCA strictly from entries in this timeline.
