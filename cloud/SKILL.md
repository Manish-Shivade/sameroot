---
name: cloud
description: Multi-cloud (AWS, Azure, Google Cloud) troubleshooting, hierarchy-aware IAM/policy
  diagnosis, FinOps cost-spike & compromise triage, and VM reachability. Implements the four SRE
  hooks under the root SKILL.md router and loads only one provider guide per session.
---

# Cloud Domain Router

Called by the root `SKILL.md` for AWS, Azure, or Google Cloud issues. Defer incident wrapping (timeline, priority, escalation, RCA, security stop-block) to `../sre/`.

## Routing steps

1. **Identify the single cloud provider first (prevents syntax mix-ups):**
   - Auto-detect from pasted input (`arn:aws:` / `i-` / `aws` → **AWS**; `/subscriptions/` / `az` / `rg-` → **Azure**; `projects/` / `gcloud` / `gce` → **GCP**).
   - If unknown, ask: *"Which cloud provider is this on — AWS, Azure, or Google Cloud?"*
   - Load **only** the matching provider guide (`cloud/guides/aws/guide.md`, `cloud/guides/azure/guide.md`, or `cloud/guides/gcp/guide.md`) plus `cloud/tools.md`.
2. **Identify access profile (plain language):**
   - If CLI/MCP output or an alert was pasted, default to **engineer voice** with a **one-line plain summary** per finding, keeping actions **read-only** until access level is confirmed.
   - Otherwise ask: *"Do you have read-only console access, workload admin access, or org/platform admin access?"* (Unsure → **Owner, console read-only**.)
3. **Load cloud shared rules (mandatory):**
   - `cloud/shared/profiles.md`
   - `cloud/shared/safety.md`
   - `cloud/shared/correlation.md`
   - Plus `sre/shared/hooks.md` and `sre/shared/security-stop.md`.
4. **Route to the matching playbook:**
   - Permission denied / AccessDenied / 403 despite allowing role → `cloud/playbooks/tickets/access-denied.md`
   - Unexpected bill / cost spike / budget anomaly / suspected key abuse → `cloud/playbooks/alerts/cost-spike.md`
   - VM unreachable / status check failed / can't SSH or RDP / won't boot → `cloud/playbooks/alerts/vm-unreachable.md`
   - No match → check Provider Health (`cloud/guides/<provider>/guide.md`) and run `cloud/playbooks/alerts/vm-unreachable.md` first-look checks.
5. **Voice toggle:** `"Explain that"` switches the rest of the session to **owner voice**.
