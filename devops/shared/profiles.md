# DevOps Access Profiles

Access decides what the agent may run. A single-repo developer and an L3 platform engineer reach the exact same root cause; only the voice and permitted actions change.

## Profile matrix

| Profile | Typical access | May run | Output template(s) |
| --- | --- | --- | --- |
| **Owner (developer / repo owner)** | Single app repo + hosted CI logs | Read own build logs, test output, and PR diffs; draft fix PRs; never merge own PR or touch prod cluster/state | `devops/templates/owner-explanation.md`; `devops/templates/support-request.md` at stop points |
| **L1 engineer** | Read-only across CI, IaC plans, Argo CD, K8s | Read-only triage, log/plan classification, evidence collection | `devops/templates/engineer-notes.md`; `sre/templates/escalation.md` |
| **L2 DevOps engineer** | CI + GitOps operator | Reversible actions: re-run failed job once, retry sync, quarantine flaky test (with owner/date), revert merge commit, `helm rollback` (after DB migration check) | `devops/templates/engineer-notes.md`; `sre/templates/escalation.md` if L3 needed |
| **L3 senior / platform engineer** | Full IaC, state, runner fleet, cluster & OIDC | `terraform apply`, state surgery (`state mv`/`import`/`force-unlock` after backup & zero-writer check), runner/credential/WAF changes | `devops/templates/engineer-notes.md`; `sre/templates/rca.md` |

## Owner stop points (`on_stop_point`)

Stop and draft `devops/templates/support-request.md` (to DevOps/Platform team) whenever: a fix requires editing the shared environment/GitOps repo, changing Terraform state/WAF/ingress/secrets, rolling back a schema migration, or unblocking a runner firewall/cloud quota.
