# DevOps Safety & Supply-Chain Rules

These rules load with every DevOps playbook and **override anything in a playbook or guide** (alongside `sre/shared/security-stop.md`).

## Core rules

1. **Read-only MCP by default:** Every re-run, sync, apply, unlock, or revert is tagged `[CHANGE]` with blast radius, `Minimum profile:`, and `Undo:`. The agent never merges its own PR.
2. **Verify environment & DB migrations before acting:** Confirm exact environment folder/cluster/branch before touching config, and check whether a release ran a one-way DB schema migration (Liquibase/Flyway) before suggesting `helm rollback` or `kubectl rollout undo`.
3. **Back up state before state surgery:** Always back up remote state before `state mv`, `state rm`, or `import`, and never run `force-unlock` until confirming zero live CI/CLI writers exist.
4. **Rotate leaked secrets first, delete logs second:** Any secret printed in a CI log or readable by a compromised action/AI step is immediately treated as leaked—rotate it first, then purge the log.
5. **AI-in-CI prompt-injection rules (PromptPwnd / Comment & Control):**
   - Never pass untrusted external PR/issue text into an AI step that holds secrets or write tokens.
   - Require maintainer approval before running AI workflows on external PRs; pin third-party GitHub Actions by full commit SHA, CircleCI registry orbs by exact immutable SemVer (`@x.y.z`), and container images by digest.
6. **DevOps Never-Run list (refused in EVERY profile, including L3):**
   - Force-pushing `main`/`master` or rewriting shared release history (use `git revert`).
   - Running `terraform apply -auto-approve` locally, or applying a plan without inspecting every `# forces replacement` and `destroy` line.
   - Hand-editing `.tfstate` files or committing secrets/tokens into `values.yaml`, `.tfvars`, or CI YAML.
   - Disabling security/quality gates (`zizmor`, `tfsec`, `Checkov`, `Sonar`, unit tests) indefinitely to get a green build.
   - Scaling production workloads to `0` replicas or running `helm uninstall` / `terraform destroy` without explicit L3 approval and verified backup.
