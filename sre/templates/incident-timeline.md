# Incident Timeline

- **Case / Incident ID:** <id>
- **Server / Service:** <sanitized host or service>
- **Priority:** <P1–P5 (pending confirmation / confirmed)>
- **T0 (Start UTC):** <YYYY-MM-DD HH:MM UTC>
- **Team mode:** <Solo | Small team | Full incident>

| Timestamp (UTC) | Event type | Detail (with evidence) | Who |
| --- | --- | --- | --- |
| `YYYY-MM-DD HH:MM` | `alert` | <exact alert text or customer report> | System |
| `YYYY-MM-DD HH:MM` | `check` | <verification + blast-radius result> | Human / AI |
| `YYYY-MM-DD HH:MM` | `finding` | <evidence-backed conclusion> | Human / AI |
| `YYYY-MM-DD HH:MM` | `action` | `[CHANGE]` <action + undo> | Human |
| `YYYY-MM-DD HH:MM` | `decision` | <promote / escalate / suppress / close> | Human |
| `YYYY-MM-DD HH:MM` | `update` | <internal or customer update sent> | Human / AI |
| `YYYY-MM-DD HH:MM` | `recovery` | <validation check + before/after metric> | Human |
