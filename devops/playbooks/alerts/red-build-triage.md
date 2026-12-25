# Red Build Triage

Applies to: alert
Tested on: GitHub Actions, GitLab CI, CircleCI, Jenkins (2026-11)

Diagnose a failed CI/CD pipeline or broken deployment build without guessing, rerunning blindly, or leaking secrets from debug logs.

> **SRE hooks:** Call `on_alert` on arrival if a red build blocks a production hotfix or release. Call `on_check` after reading the failed job logs. Call `on_stop_point` on secret exposure, supply-chain tampering, or runner compromise. Call `on_resolve` once the pipeline passes green on a verified commit.

## Find your stack

Identify four things before inspecting logs:
1. **CI platform:** GitHub Actions, GitLab CI, CircleCI, or Jenkins (see [CI Guide](../../guides/ci/guide.md)).
2. **Repo role in the three-repo model:** App repo (builds container/chart), Environment/GitOps repo (promotes versions/config), or Platform IaC repo.
3. **Trigger:** PR/MR check, merge to `main`, release tag, or scheduled nightly job.
4. **Upstream dependency:** Does this build consume an internal package, base image, or Helm chart published by another pipeline?

## First look: in the control panel

Read-only checks in the CI web UI:
1. Open the **first** failed job in the DAG (not a downstream job cancelled by `needs:` / `requires:`).
2. Compare the failing commit SHA against the last green run's commit SHA and workflow/pipeline file diff.
3. Check whether the runner/agent pool changed (image tag, OS version, ephemeral vs self-hosted runner).
4. Inspect artifact/cache hit status and whether a third-party action, orb, or plugin version changed since the last green build.
5. Check the CI platform status page for runner or registry outages.

## First look: MCP and CLI

Use read-only MCP tools first (`github`, `gitlab`, `circleci`, or `jenkins` MCP in read-only mode) or read-only CLI fallbacks:

```bash
# GitHub Actions (read-only)
gh run list --limit 10
gh run view <RUN_ID> --log-failed

# GitLab CI (read-only)
glab ci list --per-page 10
glab ci trace <JOB_ID>

# CircleCI (read-only; --failure-report applies to completed, failed runs only —
# omit the flag to inspect status on in-progress or canceled runs)
circleci run list
circleci run get <RUN_ID> --failure-report

# Jenkins (read-only)
# Fetch consoleText for the failed build number via Jenkins MCP or read-only API
```

Check for **upstream failures** before editing the failing repo:
- Look for `401 Unauthorized`, `403 Forbidden`, `404 Not Found` on private package/container registries, or `ETIMEDOUT` to internal hosts.
- Check if a secret or token was printed in stdout/stderr (if yes, stop and trigger `on_stop_point` immediately — rotate first, delete logs second).

## Follow-up questions

Ask only what the logs do not already answer:
- Did anything change outside this repo (expired PAT/deploy key, upstream library publish failure, firewall/NAT IP change on self-hosted runners)?
- Is this build blocking a P1/P2 hotfix, or is it a standard feature PR?
- Are you on a self-hosted runner inside a private VPC, or a hosted SaaS runner?

## Decision tree

1. **Secret or credential printed in build log?**
   - **STOP** (`on_stop_point`). Do not rerun or just delete logs. Rotate/revoke the exposed credential immediately, then purge logs and fix the masking/script.
2. **Upstream package, base image, or chart missing (`404`) or failed to publish?**
   - Trace upstream to the producer pipeline first. Do not pin stale workarounds in downstream repos unless mitigating a P1 hotfix.
3. **Failure happens before user code runs (checkout, auth, registry login, runner timeout)?**
   - Check expired tokens/OIDC trust policies, runner disk/memory exhaustion, or firewall allowlist drift (self-hosted runner egress IP or GitHub/CircleCI IP range blocked).
4. **Security/supply-chain scanner or action/orb fails unexpectedly after an unpinned tag update?**
   - Verify the action/orb/scanner version and commit SHA. Check for upstream supply-chain advisories (e.g., mutable tag hijack) before rerunning with secrets attached.
5. **Failure is in build/compile/test/lint step on a new commit?**
   - Isolate deterministic code/test regression vs flaky test vs dependency drift (unpinned lockfile or base image tag).
   - Check if frontend build-time `ARG` env vars are missing or pointing to the wrong environment (baked config trap).
6. **Self-hosted runner or Jenkins agent itself is unhealthy (disk full, Docker daemon dead, OOM)?**
   - Hand off host-level recovery to `linux-hosting/` or `windows-hosting/` playbooks.

## Look-alike traps

- **Downstream cascade masquerading as an app bug:** Service B fails `npm ci` / `mvn package` / `docker build` because upstream Service A's publish job failed 10 minutes earlier. Always check upstream publish jobs first.
- **Blind rerun hiding a real regression or secret leak:** Clicking "Rerun failed jobs" without reading the log wastes runner minutes and can re-trigger destructive or leaking steps.
- **Unpinned `:latest` or mutable tag drift:** A workflow that passed yesterday with zero code changes breaks today because a base image, GitHub Action (`@v2` instead of full 40-char SHA), or mutable CircleCI orb reference (partial `@1`/`@1.2` or `@dev:*`/`@volatile` instead of exact `@x.y.z`) shifted upstream.
- **Baked build-time config mismatch:** A frontend Docker build succeeds with dev `ARG` values baked in, or fails in prod because a build-time variable was only added to runtime Helm `values.yaml`.
- **Firewall blocking CI runner:** Build fails on `curl`/`ssh`/registry push with `connection timed out` — looks like a dead target server, but the runner's egress IP was dropped from the target firewall/WAF/security group.
- **AI-in-CI prompt injection:** An external PR title, comment, or issue body manipulates an AI triage/review step in CI into exfiltrating secrets or running shell commands. Never pass untrusted PR text into an AI step that holds write tokens or secrets.

## Fix by profile

### Owner / Developer (read-only on prod CI config; PR write on app repo)
- Fix deterministic code, test, or lockfile regressions on the feature branch and push a new commit.
- Never disable tests, linters, or security scans just to turn a PR green.

### Owner / Developer or L2 (CI pipeline triage)
`[CHANGE]` **Pin mutable action, orb, or base image to an immutable ref via PR**
- Blast radius: Scoped to that workflow or Dockerfile on the target branch; requires code-owner review before merging to `main`.
- Minimum profile: Owner (developer / repo owner) or L2 DevOps engineer
- Action: Replace floating tags with the immutable equivalent in the workflow/Dockerfile PR: full 40-char commit SHA for GitHub Actions (`@v1` → `@<40-char-sha>`), exact SemVer for CircleCI registry orbs (`@1`/`@1.2` → `@1.2.3`), or `image@sha256:...` digest for container images (`:latest`).
- Undo: Revert the PR commit (`git revert <SHA>`) and push to restore the previous reference.

### L3 (Runner fleet, OIDC & supply-chain incident)
`[CHANGE]` **Rotate expired CI OIDC/token or update runner egress allowlist**
- Blast radius: Updates CI authentication trust or runner firewall allowlist for the targeted pipeline/environment.
- Minimum profile: L3 senior / platform engineer
- Action: Issue a fresh short-lived OIDC trust or scoped token in the secret store (never commit to git), then trigger a single verification run.
- Undo: Restore the previous valid secret version in the secret manager if the new credential lacks a required scope (only if the old credential was not leaked).

`[CHANGE][BREAK-GLASS]` **Quarantine compromised runner or disable affected workflow**
- Blast radius: Halts builds on the affected workflow/runner token across the repo or runner pool until forensics and rotation complete.
- Minimum profile: L3 senior / platform engineer (with SRE `on_stop_point` logged)
- Action: Disable the compromised workflow/runner token, revoke all secrets accessible to that environment, and preserve logs for forensics.
- Undo: Re-enable the workflow only after rotating credentials, pinning all third-party actions/images by SHA/digest, and verifying on an isolated staging run.

## Stop points

Trigger `on_stop_point` and escalate immediately if:
- Any secret, API key, private key, or cloud credential appeared in build logs or artifacts (rotate first, delete logs second).
- A third-party action, orb, or scanner shows signs of supply-chain compromise or unexpected outbound network calls.
- Someone asks to force-push `main`, bypass branch protection, or disable security/quality gates on production.
- An AI step inside CI was triggered by untrusted external PR/issue text with write tokens or secrets mounted.

## Validate

1. Confirm the failing job passes green on the exact target commit SHA (not a skipped check).
2. Confirm no secrets appear in the new run's logs or uploaded artifacts.
3. Confirm the produced artifact/container image carries the expected tag/digest and environment build args.
4. Record the root cause and fix link, then call `on_resolve`.

## Output

Use the matching template:
- Internal notes: [Engineer Notes](../../templates/engineer-notes.md)
- Developer/owner update: [Owner Explanation](../../templates/owner-explanation.md)
- Escalation or post-incident review: canonical `sre/templates/escalation.md` or `sre/templates/rca.md`
