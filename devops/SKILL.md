---
name: devops
description: Failure-first DevOps troubleshooting across CI pipelines (CircleCI, Jenkins, GitHub
  Actions, GitLab CI), Terraform/OpenTofu plan review and state locks, GitOps (Argo CD, Flux),
  and Helm/Kubernetes. Implements the four SRE hooks under the root SKILL.md router.
---

# DevOps Domain Router

Called by the root `SKILL.md` for red builds, Terraform/OpenTofu plan reviews, GitOps sync issues, and Kubernetes/Helm release failures. Defer incident wrapping (timeline, priority, escalation, RCA, security stop-block) to `../sre/`.

## Routing steps

1. **Identify the active layer first (keeps context lean):**
   - Red build / failed CI step / flaky test / runner issue → load `devops/guides/ci/guide.md` and open `devops/playbooks/alerts/red-build-triage.md`.
   - Terraform/OpenTofu plan review, `# forces replacement`, drift, or stuck state lock → load `devops/guides/terraform/guide.md` and open `devops/playbooks/tasks/plan-review.md`.
   - Argo CD / Flux `OutOfSync` or `Degraded`, Helm release failure, `CrashLoopBackOff`, `OOMKilled`, or green deploy serving stale app → load `devops/guides/k8s-helm/guide.md` and open `devops/playbooks/alerts/app-out-of-sync.md`.
2. **Identify access profile:**
   - If logs/plan/diff were pasted, use **engineer voice** with a **one-line plain summary** per finding, keeping actions **read-only** until access level is confirmed.
   - Otherwise ask: *"Are you a developer/owner with access to this repo only, or a DevOps/platform engineer (L1 read-only, L2 reversible ops, or L3 apply/state/creds)?"* (Unsure → **Owner**.)
3. **Load devops shared rules (mandatory):**
   - `devops/shared/profiles.md`
   - `devops/shared/safety.md`
   - `devops/shared/correlation.md`
   - Plus `sre/shared/hooks.md`, `sre/shared/security-stop.md`, and `devops/tools.md`.
4. **Cross-domain seams:**
   - Runner IP blocked by server firewall or `terraform.tfstate` exposed in web root → hand off to `linux-hosting/`.
   - Cloud quota, OIDC trust, or cost delta → hand off to `cloud/`.
   - Production outage from bad release → open `sre/01-intake-triage.md` and roll back first.
5. **Voice toggle:** `"Explain that"` switches the rest of the session to **owner voice**.
