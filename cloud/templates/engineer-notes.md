# Cloud Engineer Investigation Notes

- **Date / Time (UTC):** <YYYY-MM-DD HH:MM UTC>
- **Cloud / Account / Region:** <AWS | Azure | GCP · sanitized account/project · region(s)>
- **Profile:** <L1 | L2 | L3>
- **Symptom / Alert:** <exact alert or ticket>

## Evidence availability check
- **Provider Health:** <Healthy | Active event>
- **Audit / Flow / LB Logs:** <Present | Missing (flag gap explicitly)>

## Checks and findings
### Check 1: <what was checked (hierarchy / path / billing / resource)>
- **Finding:** <one-line conclusion above raw output>
- **Plain summary:** <one-line plain-language takeaway>
```text
<sanitized MCP / CLI output>
```

## Root cause
- **Confirmed / Likely cause:** <single evidence-backed root cause>

## Actions proposed / taken
- `[CHANGE]` (IaC PR) or `[CHANGE][BREAK-GLASS]` (P1 containment) — **Cost delta:** <est. monthly or "P1 bypass — reconcile post-incident"> | **Undo:** `<rollback>`

## Validation & Status
- **Check:** `<read-only verification>` → <before → after>
- **IaC drift reconciliation needed?** <Yes (ticket link) | No>
- **Status:** <Resolved | Monitoring | Escalated via sre/templates/escalation.md>
