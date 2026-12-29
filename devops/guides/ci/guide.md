# CI/CD Platforms Guide

Based on: GitHub Actions, GitLab CI, CircleCI, and Jenkins official documentation (2026)
Updated: 2026-11-28

## Identity

| Platform | Config file | Execution unit | Auth / secrets | Official MCP / CLI |
|---|---|---|---|---|
| **GitHub Actions** | `.github/workflows/*.yml` | Workflow → Job → Step | OIDC (`id-token: write`), repo/env secrets | GitHub MCP (read-only), `gh` |
| **GitLab CI** | `.gitlab-ci.yml` | Pipeline → Stage → Job | OIDC (`id_tokens`), CI/CD masked variables | GitLab MCP (read-only), `glab` |
| **CircleCI** | `.circleci/config.yml` | Workflow → Job → Step | Contexts, OIDC v2, project env vars | CircleCI MCP (read-only), `circleci` |
| **Jenkins** | `Jenkinsfile` (Declarative/Scripted) | Pipeline → Stage → Step | Jenkins Credentials store, agent labels | Jenkins MCP / read-only REST API |

## Health checks

Read-only verification across platforms:

| Check | GitHub Actions | GitLab CI | CircleCI | Jenkins |
|---|---|---|---|---|
| Recent runs | `gh run list --limit 10` | `glab ci list` | `circleci run list` | Job build history UI / API |
| Failed log | `gh run view <ID> --log-failed` | `glab ci trace <JOB_ID>` | `circleci run get <RUN_ID> --failure-report` *(completed, failed runs only; omit flag for in-progress/canceled runs)* (or MCP) | `.../consoleText` |
| Runner health | Settings → Actions → Runners | Admin/Project → Runners | Self-hosted runner inventory | Manage Jenkins → Nodes |
| Config lint | `actionlint` (local) | `glab ci lint` | `circleci config validate` | Declarative Linter API |

## Common failures

- **Upstream publish cascade:** Downstream build fails `404`/`401` fetching an internal library, base image, or Helm chart whose producer pipeline failed earlier.
- **Expired credentials / broken OIDC:** Static PATs, deploy keys, or cloud IAM role trust policies expire silently; prefer short-lived OIDC federation over static keys.
- **Unpinned third-party actions, orbs, or scanners:** Floating tags (`@v2`, `:latest`, partial orb ranges like `@1`/`@1.2`, or `@dev:*`/`@volatile`) introduce breaking changes or supply-chain hijacks; pin GitHub Actions by full 40-char commit SHA, CircleCI registry orbs by exact immutable SemVer (`@1.2.3`), and container images by `@sha256:...` digest.
- **Build-time vs runtime config mismatch:** Frontend SPAs bake `ARG` values during `docker build`; building with dev args and promoting to prod routes prod traffic to dev backends.
- **Self-hosted runner drift / firewall drops:** Runner disk fills with dangling Docker layers, or runner egress IPs are blocked by target firewalls/security groups.

## Pain points

- **Secret leakage in debug logs:** Enabling `set -x` or dumping `env` prints tokens into CI logs. Always rotate/revoke the credential *first*, then delete the log—never treat log deletion as containment.
- **AI-in-CI prompt injection (PromptPwnd / Comment & Control):** Untrusted external PR titles, commit messages, or issue comments fed into an AI CI step with write tokens or secrets can exfiltrate credentials or modify code. Keep AI triage steps read-only and secret-free on untrusted forks/PRs.
- **Three-repo handoff blind spots:** App repos build images/charts, environment repos bump `Chart.yaml`/`values.yaml` (often auto-deploying on `main` without approval), and platform repos manage clusters/VPCs. Always verify which repo owns the failing stage.

## Version notes

- **Supply-chain hardening (2025–2026):** Mutable tag hijacks (such as the Trivy `v0.69.4` / CVE-2026-33634 supply-chain compromise) reinforced strict pinning—full commit SHAs for GitHub Actions, exact immutable SemVer (`@x.y.z`) for CircleCI registry orbs, and `@sha256:...` digests for container images and scanners—plus egress restrictions on build runners.
- **OIDC federation:** GitHub Actions, GitLab CI, and CircleCI all support native OIDC tokens for AWS/Azure/GCP; flag long-lived static cloud keys in CI as a high-priority remediation item.

## References

- GitHub Actions documentation: `https://docs.github.com/en/actions`
- GitLab CI/CD documentation: `https://docs.gitlab.com/ee/ci/`
- CircleCI documentation: `https://circleci.com/docs/`
- Jenkins Pipeline documentation: `https://www.jenkins.io/doc/book/pipeline/`
