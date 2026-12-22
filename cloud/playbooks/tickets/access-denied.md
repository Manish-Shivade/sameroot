# Access Denied (Hierarchy-Aware IAM / Policy Triage)

Applies to: ticket
Tested on: AWS Organizations (IAM/SCP), Azure Management Groups (RBAC/Azure Policy), Google Cloud (Folders/IAM/Org & Deny Policies), 2026-11-29
SRE hooks: `on_alert` (if blocking incident mitigation), `on_check` (log policy trace to timeline), `on_stop_point` (escalate org-level denies / support request), `on_resolve` (validate least-privilege access & close)

## Find your stack

Identify the single cloud provider first (`cloud/SKILL.md`) and load **only** that provider's guide (`aws`, `azure`, or `gcp`):

- **Console (owner-safe):** Capture the exact error message, principal (user/role/service account), target resource ID, and region.
- **Hierarchy context:** Note which account / subscription / project and parent OU / management group / folder the resource belongs to.

## First look: in the control panel

Read-only checks when the user has **Owner, console read-only** access:

- **AWS:** Open **CloudTrail → Event history**, filter by `Error code = AccessDenied` or `UnauthorizedOperation`, and check whether the error mentions an **explicit deny in a service control policy**, **permissions boundary**, or **identity-based policy**.
- **Azure:** Open **Activity Log** on the subscription/resource group, check `AuthorizationFailed` or `RequestDisallowedByPolicy`, and inspect **Access control (IAM) → Check access** + **Policy → Compliance**.
- **Google Cloud:** Open **IAM & Admin → Policy Troubleshooter** (or **Cloud Audit Logs** filtering `protoPayload.status.code=7`), and inspect inherited folder/org **Organization Policies** and **IAM Deny Policies**.

## First look: MCP and CLI

Run read-only discovery via the provider's MCP server (`--read-only`) or CLI (see the active provider's `guide.md` for exact syntax; `on_check` logs findings):

1. **Evidence check first:** Confirm audit logs (CloudTrail / Activity Log / Cloud Audit Logs) are enabled and returning events. If missing, state the gap plainly before guessing.
2. **Walk up the hierarchy before blaming the role:**
   - Check inherited org/OU/management-group/folder guardrails (SCP / Azure Policy / Org Policy / IAM Deny Policy).
   - Check role **Permissions Boundaries** or **Session Policies** (federation/STS/PIM).
   - Check **Resource-based policies** (S3/KMS, Key Vault firewall/access policy, VPC Endpoint policy).
3. **Check provider health:** Confirm IAM/STS/Entra ID is not experiencing an active provider outage.

## Follow-up questions

1. **Did this work before?** If yes, what changed in the last 24 hours (role edit, OU/folder move, new policy assignment, or key rotation)?
2. **Scope:** Is only one principal blocked, or everyone in the account/subscription/project?
3. **Region / Condition:** Is the action running in an approved region and from an expected VPC/IP?

## Decision tree

Follow `cloud/shared/correlation.md`:

1. **Error cites an inherited org guardrail (AWS SCP, Azure Policy `RequestDisallowedByPolicy`, GCP Org/IAM Deny Policy):**
   - Adding more IAM permissions to the role will **never** fix this. Open the single active provider guide ([`guides/aws/guide.md`](../../guides/aws/guide.md), [`guides/azure/guide.md`](../../guides/azure/guide.md), or [`guides/gcp/guide.md`](../../guides/gcp/guide.md)) to inspect the policy and verify whether the guardrail is intentional (e.g., disallowed region or unencrypted resource) before requesting an exception.
2. **Error cites a Permissions Boundary, Session Policy, or expired JIT/PIM elevation:**
   - The role's effective permissions are capped by the boundary/session, or PIM elevation expired.
3. **Error occurs only on a specific bucket, KMS key, Key Vault, or VPC Endpoint:**
   - Resource-based policy or private network condition (`aws:SourceVpc`, Key Vault firewall) is explicitly denying the caller.
4. **Error occurs due to missing identity-based permission in the workload account:**
   - Draft the minimal least-privilege IaC diff (`[CHANGE]`), never wildcard `*:*` admin access.

## Look-alike traps

- **Inherited deny disguised as a broken role:** An account `AdministratorAccess` role still gets `AccessDenied` when an SCP or GCP Deny policy blocks the region or service.
- **Disallowed region or missing required tag:** Often looks like an IAM bug when it's actually a guardrail enforcing region/tag compliance.
- **Stale federation / PIM token:** Role was granted minutes ago, but the caller is still reusing an old cached session token.

## Fix by profile

Apply only after evidence confirms the exact policy layer (`on_check` after each step):

### Owner, account admin / L2 operator
- `[CHANGE]` Propose a least-privilege IaC PR diff (Terraform / Bicep / CloudFormation) granting only the required action on the specific resource ARN/ID (with an expiry if temporary). Show estimated cost delta (`$0` for IAM policy edits).
  - **Blast radius:** Scoped strictly to that single principal and target resource.
  - **Minimum profile:** Owner (account admin) or L2 operator
  - **Undo:** Revert the IaC PR and apply the previous state.

### L3 platform admin
- `[CHANGE]` If a legitimate workload is blocked by an overly broad org guardrail, propose an IaC PR diff updating the SCP / Azure Policy / Org Policy exemption scoped strictly to that OU/account/tag—keeping explicit break-glass and IaC-runner exclusions intact (`cloud/shared/safety.md`).
  - **Blast radius:** Affects accounts/subscriptions under the targeted OU/management group/folder.
  - **Minimum profile:** L3 platform admin (JIT elevated)
  - **Undo:** Revert the IaC PR to restore the prior guardrail definition.

## Stop points

Fire `on_stop_point` (`sre/shared/hooks.md`):
- **Owner, console read-only / L1 engineer:** Stop after identifying the exact denying policy and hand off via `cloud/templates/support-request.md` (owners) or `sre/templates/escalation.md` (L1).
- **Inherited org SCP / Azure Policy / GCP Org Policy:** L2 operators and workload owners cannot override org guardrails—escalate to L3 Platform Admin.
- **Unauthorized principal probing sensitive resources in audit logs:** Trigger `sre/shared/security-stop.md` immediately.

## Validate

Fire `on_resolve` (`sre/shared/hooks.md`) once verified:
- Re-run the read-only policy simulator / troubleshooter (`aws iam simulate-principal-policy`, Azure **Check access**, GCP **Policy Troubleshooter**) and confirm the previously denied action now succeeds without broadening unrelated permissions. *(On AWS, pass `--context-entries` for conditional SCP keys such as `aws:RequestedRegion`—the simulator does not expose matched SCP statements or missing SCP context keys, and the console cannot supply SCP-only condition keys.)*

## Output

- **Owners:** [`cloud/templates/owner-explanation.md`](../../templates/owner-explanation.md) (+ [`cloud/templates/support-request.md`](../../templates/support-request.md) at stop points).
- **L1 / L2 engineer:** [`cloud/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/escalation.md`](../../../sre/templates/escalation.md) if escalating).
- **L3 platform admin:** [`cloud/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/rca.md`](../../../sre/templates/rca.md) if tied to a P1–P2 outage).
