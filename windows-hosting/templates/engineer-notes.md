# Windows Engineer Investigation Notes

- **Date / Time (UTC):** <YYYY-MM-DD HH:MM UTC>
- **Profile / Scope:** <L1 | L2 | L3> · <Managed | Unmanaged>
- **Target:** <sanitized host / OS build / domain>
- **Symptom / Alert:** <exact alert or ticket summary>

## Checks and findings

### Check 1: <what was checked>
- **Finding:** <one-line conclusion above raw output>
- **Plain summary:** <one-line plain-language takeaway>
```text
<sanitized PowerShell / Event Viewer / GUI output>
```

## Root cause
- **Confirmed / Likely cause:** <single evidence-backed root cause>
- **Ruled-out traps:** <e.g., SQL uncapped RAM, Windows Update cleanup, 2-session RDP limit>

## Actions taken
- `[CHANGE]` <description> — **Old → New:** `<old>` → `<new>` | **Undo:** `<rollback>`
- *(If read-only / L1: "None — read-only triage.")*

## Validation
- **Check run:** `<PowerShell or probe>`
- **Result:** <before → after>

## Current status
- <Resolved | Monitoring | Escalated via sre/templates/escalation.md>
