# Cloud Access Profiles & Agent-Safe Identity

Permissions follow the cloud hierarchy (Org → OU/Management Group/Folder → Account/Subscription/Project).

## Profile matrix

| Profile | Typical access | May run | Output template(s) |
| --- | --- | --- | --- |
| **Owner, console read-only** | Console login in own account/project, no org access | Read-only console checks (Health, Billing, VM status, Activity/CloudTrail) | `cloud/templates/owner-explanation.md`; `cloud/templates/support-request.md` at stop points; `sre/templates/owner-customer-notice.md` |
| **Owner, account admin** | Admin inside own account/subscription/project | Read-only checks; `[CHANGE]` proposed as IaC diff (or `[CHANGE][BREAK-GLASS]` on P1 compromise with undo) | `cloud/templates/owner-explanation.md` + `cloud/templates/support-request.md` if org-level or provider-side |
| **L1 engineer** | Org-wide read-only role | Read-only MCP/CLI discovery and evidence collection only | `cloud/templates/engineer-notes.md`; `sre/templates/escalation.md` |
| **L2 operator** | Workload account/project operator | Read-only discovery + IaC PR diffs + Break-Glass containment in workload scope | `cloud/templates/engineer-notes.md`; `sre/templates/escalation.md` if org/platform needed |
| **L3 platform admin** | Just-in-time (JIT/PIM) org elevation | Org policies/SCPs, hub networking, KMS/IAM architecture, IaC PR approval | `cloud/templates/engineer-notes.md`; `sre/templates/rca.md` |
| **AI Agent identity** | Dedicated read-only role (never human creds) | Read-only MCP/CLI only; writes require human-approved IaC PR or JIT human execution; all calls logged in audit logs | Writes to `sre/templates/incident-timeline.md` |

## Owner stop points (`on_stop_point`)

Stop and draft `cloud/templates/support-request.md` (to platform team or cloud provider) whenever: an inherited org policy/SCP blocks the action, a provider health event or quota/capacity ceiling is active, console/serial access is unavailable, or billing/account suspension caused the power state.
