# DevOps Engineer Investigation Notes

- **Date / Time (UTC):** <YYYY-MM-DD HH:MM UTC>
- **Layer & Tool:** <CI | Terraform/OpenTofu | Argo CD/Helm/K8s> · <exact environment>
- **Profile:** <L1 | L2 | L3>
- **Symptom / Run:** <pipeline URL/ID, PR, or alert>

## Checks and findings
### Check 1: <first failing step / plan diff / sync diff>
- **Finding:** <one-line conclusion above raw output>
- **Plain summary:** <one-line plain-language takeaway>
```text
<sanitized log / plan / event excerpt>
```

## Root cause
- **Confirmed / Likely cause:** <single evidence-backed cause>
- **Cross-repo / migration impact:** <e.g., upstream package repo, DB migration check, CDN cache>

## Actions proposed / taken
- `[CHANGE]` <PR / revert / re-run / sync> — **Blast radius:** <env/service> | **Undo:** `<rollback>`

## Validation & Status
- **Check:** <green build / clean plan / Ready pods + smoke test>
- **Status:** <Resolved | Monitoring | Escalated via sre/templates/escalation.md>
