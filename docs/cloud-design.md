# Cloud Engineer Skills: Revised Design (`cloud/`)

Nov 29, 2026 · @Manish

## Positioning

Major cloud providers now ship official MCP servers (AWS MCP servers, Azure MCP Server 3.0 with `--read-only`, Gemini Cloud Assist MCP) and single-cloud ops agents. This repo sits above them as the **provider-neutral judgment layer**: telling an AI agent which tools to call, in what order, and with what guardrails across AWS, Azure, and Google Cloud.

## Key architectural revisions incorporated

1. **Two change modes (`cloud/shared/safety.md`):**
   - **Standard (`[CHANGE]`):** Proposed as an IaC PR diff (Terraform / Bicep / CloudFormation) with mandatory plan review (`destroy`/`replace` check) before human apply.
   - **Break-Glass Containment (`[CHANGE][BREAK-GLASS]`):** Permitted *only* during active P1 outages or credential compromise (e.g., deactivating a leaked IAM key or attaching a deny-all quarantine policy immediately), followed by a mandatory IaC reconciliation task to eliminate drift.
2. **Cloud Never-Run list:**
   - Never schedule deletion of a KMS key (or shorten its waiting period).
   - Never run `terraform apply` without inspecting `destroy` / `replace` lines (especially on stateful DBs/volumes).
   - Never attach an org-wide SCP / Deny policy without explicit break-glass and IaC-runner exclusions.
   - Never disable CloudTrail, Azure Activity Log, or Cloud Audit Logs during a cost spike.
   - Never make storage public or open `0.0.0.0/0` as a fix.
3. **Cost-before-action with P1/P2 bypass:**
   - Mandatory for Deployments, FinOps, Tasks, and P3–P5 fixes.
   - Non-blocking during active P1–P2 mitigation (note a quick rough estimate if obvious, mitigate first, reconcile cost afterward).
4. **Single-cloud context loading:**
   - `cloud/SKILL.md` identifies the active cloud (`AWS`, `Azure`, or `GCP`) first and loads **only that provider's guide** (`cloud/guides/<provider>/guide.md`).
   - `scripts/build_prompts.py` emits per-cloud paste-in prompts (e.g., `cost-spike-aws.txt`, `access-denied-azure.txt`) so provider syntax never mixes in context.
5. **Unused-regions compromise check:**
   - `cost-spike.md` explicitly checks **all regions** (not just the team's primary region) for unauthorized compute/GPU launches and triggers `sre/shared/security-stop.md` + Break-Glass key revocation on unauthorized principals.
6. **Tool- and price-agnostic repo rule:**
   - Support-plan pricing stays out of the repo; the repo encodes only the durable decision rule: *pay the provider when you need the provider to act (capacity reservations, pre-warming, service-team escalation, forensics); use open recipes (Prowler, Checkov, Trivy, Cloud Custodian, OpenCost, Infracost, FOCUS exports) for reviews, checks, cost analysis, and launch readiness.*

## v0.1 Pilot scope (`cloud/`)

- **Playbooks:** `playbooks/tickets/access-denied.md`, `playbooks/alerts/cost-spike.md`, `playbooks/alerts/vm-unreachable.md` (all wired to the 4 SRE hooks).
- **Guides:** `guides/aws/guide.md`, `guides/azure/guide.md`, `guides/gcp/guide.md`, plus `tools.md` and `cases/provider-outage-template.md`.
- **Evals:** `evals/access-denied/case-01` (inherited AWS SCP deny) and `evals/cost-spike/case-01` (leaked IAM key launching GPU instances in an unused region → Security stop-block + Break-Glass revocation).
- **Next roadmap additions:** Paid-to-open recipe playbooks (`estate-review`, `launch-readiness`, `logging-gap-audit`) and populated `cases/` from AWS Post-Event Summaries, Azure PIRs, and GCP Service Health reports.
