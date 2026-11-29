# DevOps Skills: Revised Design (`devops/`)

Nov 29, 2026 · @Manish

## Positioning

DevOps in this monorepo covers everything between a commit and a running change: CI pipelines (CircleCI, Jenkins, GitHub Actions, GitLab CI), Terraform/OpenTofu, GitOps (Argo CD, Flux), Helm/Kubernetes, supply-chain security, and release safety. Every playbook is **failure-first** (red build, risky plan, OutOfSync/Degraded app) and sits above official MCP servers in read-only mode.

## Gaps fixed and generic operational patterns added

1. **Build-time vs. runtime config & two-layer config traps (`devops/shared/correlation.md`, `k8s-helm` guide):**
   - Frontend SPAs often bake environment variables at build time (`Dockerfile ARG`), while backend microservices pull runtime settings from a central config server (e.g., Spring Cloud Config) layered over Helm `values.yaml`. Playbooks explicitly verify *which layer is the actual source of truth* and check central config-server health before blaming the app pod.
2. **One-way database migrations & rollback guardrails (`devops/shared/safety.md`):**
   - App-startup schema migrations (Liquibase/Flyway) cannot be undone simply by running `helm rollback` or `kubectl rollout undo`. Playbooks require checking whether the release ran a schema migration before rolling back an image, and forbid editing or reordering already-applied changesets.
3. **Lying readiness probes, missing resource limits, and single-replica production traps (`k8s-helm` guide):**
   - A readiness probe that checks only the local web server (`/ready`) stays `1/1 Ready` while upstream APIs or databases are down. Playbooks flag `resources: {}`, `replicas: 1` in prod, and shallow probes as root causes of silent cascades.
4. **Terraform environment isolation & fake safety inputs (`terraform` guide, `plan-review.md`):**
   - Verify exact environment folder and cloud profile before running `plan` (especially in separate-folder layouts without workspaces), verify `prevent_destroy` is wired into an actual `lifecycle` block rather than an unused variable, never hand-edit `.tfstate`, and never run `terraform apply -auto-approve` locally.
5. **Supply-chain & AI-in-CI prompt-injection hardening (`devops/shared/safety.md`, `ci` guide):**
   - Pin third-party actions/orbs by full commit SHA and container images by digest; verify scanner releases (after 2025–2026 action/scanner supply-chain compromises); never pass untrusted external PR/issue text into an AI CI step that holds secrets or write permissions; rotate leaked secrets *first*, delete logs *second*.
6. **Three-repo separation mental model:**
   - Distinguishes **Application repos** (build images + versioned charts), **Environment/GitOps repos** (`Chart.yaml` version bumps vs. riskier `values.yaml` behavior edits), and **Platform IaC repos** (cluster/VPC/DB/DNS/cert foundation)—catching cross-repo drift (like stale CDN cache invalidation or mismatched cert ARNs) early.

## v0.1 Pilot scope (`devops/`)

- **Playbooks:** `playbooks/alerts/red-build-triage.md`, `playbooks/tasks/plan-review.md`, `playbooks/alerts/app-out-of-sync.md` (all wired to the four SRE hooks).
- **Guides:** `guides/ci/guide.md`, `guides/terraform/guide.md`, `guides/k8s-helm/guide.md`, plus `tools.md`.
- **Evals:** `evals/red-build-triage/case-01` (upstream publish failure + secret leaked in debug log + messy owner run) and `evals/plan-review/case-01` (RDS attribute change triggering `# forces replacement` on production DB + owner run).
