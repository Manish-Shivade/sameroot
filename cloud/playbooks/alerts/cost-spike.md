# Cost Spike (FinOps + Compromise Triage)

Applies to: alert
Tested on: AWS Billing & Cost Management / CloudTrail, Azure Cost Management / Activity Log, Google Cloud Billing / Cloud Audit Logs, 2026-11-29
SRE hooks: `on_alert` (verify anomaly, check blast radius across accounts, open timeline), `on_check` (log cost & audit findings), `on_stop_point` (immediate `security-stop.md` + Break-Glass if compromise detected), `on_resolve` (confirm spend rate stabilized & reconcile IaC)

## Find your stack

Identify the single cloud provider (`cloud/SKILL.md`) and load **only** that provider's guide (`aws`, `azure`, or `gcp`):

- **Console (owner-safe):** Open the Billing / Cost Anomaly view and note the exact **date/hour the spike started**, **top service**, **account/subscription/project**, and **region(s)** driving the jump.

## First look: in the control panel

Read-only checks for **Owner, console read-only** or **Owner, account admin**:

- **Group spend by `Service` AND `Region` (all regions, not just your primary region!):** Look for sudden compute/GPU (`EC2`, `Virtual Machines`, `Compute Engine`), NAT Gateway / data transfer, serverless invocations, or AI/model token spikes.
- **Cross-check Audit Logs:** Open CloudTrail / Azure Activity Log / Cloud Audit Logs for the exact start window to see *which principal* created new resources or triggered the spike.

## First look: MCP and CLI

Run read-only billing + audit queries via the active provider's MCP server (`--read-only`) or CLI (`on_check` logs numbers to `sre/templates/incident-timeline.md`):

1. **Evidence check:** Confirm billing export / Cost Anomaly Detection and audit logs exist across **all regions** (flag any missing audit coverage explicitly).
2. **Break down the spike** by: `Account/Project` → `Region (ALL regions)` → `Service` → `Usage Type` (e.g., `BoxUsage:p4d`, `NatGateway-Bytes`, `LogIngestion`).
3. **Correlate with Audit Logs:** Identify the exact IAM user, role, or service account that launched or scaled the spiking resource.

## Follow-up questions

1. **Planned event?** Was there a product launch, load test, data backfill, or new AI/ML job started at the exact timestamp of the spike?
2. **Unused region or unfamiliar principal?** Do the spiking resources sit in a region your team never uses (e.g., `ap-southeast-3`, `eu-south-2`), or were they created by an unknown/static IAM key?
3. **Current burn rate:** Is the spike still actively growing hourly (P1/P2 urgency) or a one-time historical charge (P3/P4)?

## Decision tree

Follow `cloud/shared/correlation.md`:

1. **Unauthorized principal, static IAM key, or GPU/compute instances launched in unused regions:**
   - **Active credential compromise (P1)!** Fire `on_stop_point` immediately: run `sre/shared/security-stop.md` + **`[CHANGE][BREAK-GLASS]`** key deactivation / quarantine (do **not** wait for a Terraform PR while burn rate climbs). Open the active provider guide ([`guides/aws/guide.md`](../../guides/aws/guide.md), [`guides/azure/guide.md`](../../guides/azure/guide.md), or [`guides/gcp/guide.md`](../../guides/gcp/guide.md)).
2. **Legitimate workload with runaway autoscaling, recursive serverless loop, or NAT Gateway / cross-AZ transfer spike:**
   - Identify the misbehaving deployment/loop in logs/metrics; cap concurrency or fix the routing/VPC endpoint via IaC PR (or Break-Glass concurrency cap if active P1).
3. **Log ingestion / monitoring cost explosion:**
   - Find the noisy service or debug-logging deploy—**never disable CloudTrail / Activity Log / Cloud Audit Logs** (`cloud/shared/safety.md`).
4. **Idle/orphaned resources (unattached disks, old snapshots, forgotten test clusters):**
   - Estimate savings first, verify owner sign-off, and clean up via IaC PR or scheduled decommission.

## Look-alike traps

- **Checking only the primary region:** Attackers deliberately launch GPU/mining VMs in unused regions so default console dashboards miss them.
- **Waiting for a Terraform PR during active key abuse:** Standard IaC-only discipline does not override P1 Break-Glass containment (`cloud/shared/safety.md`).
- **Disabling audit logs to "save money":** Violates the Cloud Never-Run list and blinds security forensics.
- **Legitimate business growth mistaken for waste:** Check unit economics (cost per request/customer) before throttling a healthy traffic surge.

## Fix by profile

Apply only after evidence confirms the exact branch (`on_check` after each step):

### Owner, account admin / L2 operator (Break-Glass — P1 compromise ONLY)
- `[CHANGE][BREAK-GLASS]` Immediately **deactivate** (do not delete yet, to preserve forensic metadata) the confirmed compromised static access key or attach an explicit `DenyAll` quarantine policy, and stop/contain unauthorized compute instances after preserving audit logs.
  - **Blast radius:** Stops unauthorized API calls and active compute burn for that compromised credential immediately; requires mandatory follow-up IaC reconciliation.
  - **Minimum profile:** Owner (account admin) or L2 operator (with Security/L3 notified immediately)
  - **Undo:** Re-enable the access key or detach the quarantine policy only after Security confirms false positive.

### Owner, account admin / L2 / L3 engineer (Non-compromise FinOps fix)
- `[CHANGE]` Propose an IaC PR diff (Terraform / Bicep / CloudFormation) to cap runaway autoscaling/serverless concurrency, add a VPC Gateway Endpoint (eliminating NAT data transfer charges), or right-size idle resources—showing estimated monthly cost delta before approval.
  - **Blast radius:** Scoped to the targeted service/autoscaling group or route table.
  - **Minimum profile:** Owner (account admin) or L2 operator
  - **Undo:** Revert the IaC PR and apply previous configuration.

## Stop points

Fire `on_stop_point` (`sre/shared/hooks.md`):
- **Compromise confirmed:** Run `sre/shared/security-stop.md` (restricted channel, preserve audit logs, escalate to Security / L3, never disclose unconfirmed breach details to customers).
- **Owner, console read-only / L1 engineer:** Stop after identifying the spiking service, region, and principal; hand off via `cloud/templates/support-request.md` or `sre/templates/escalation.md`.
- **Billing credit / fraud dispute with provider:** Open a provider billing support case with the sanitized timeline and audit evidence.

## Validate

Fire `on_resolve` (`sre/shared/hooks.md`) once verified:
- Confirm hourly spend rate / active instance count across **all regions** returns to baseline, zero new unauthorized API calls appear in audit logs, and any Break-Glass containment has a tracked IaC reconciliation ticket.

## Output

- **Owners:** [`cloud/templates/owner-explanation.md`](../../templates/owner-explanation.md) (+ [`cloud/templates/support-request.md`](../../templates/support-request.md) at stop points).
- **L1 / L2 engineer:** [`cloud/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/escalation.md`](../../../sre/templates/escalation.md) and [`sre/templates/status-update.md`](../../../sre/templates/status-update.md) for active P1/P2).
- **L3 platform admin:** [`cloud/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/rca.md`](../../../sre/templates/rca.md) for P1–P2 incidents).
