# App Out of Sync / Rollout Degraded

Applies to: alert
Tested on: Argo CD 2.11+, Flux v2, Helm 3, Kubernetes 1.29+ (2026-11)

Diagnose a GitOps application stuck `OutOfSync`, `Degraded`, or `Progressing`—or pods entering `CrashLoopBackOff` / `OOMKilled` after a rollout—without triggering a destructive rollback over a one-way database migration.

> **SRE hooks:** Call `on_alert` immediately when a production rollout degrades user traffic. Call `on_check` after inspecting GitOps sync status, pod events, and migration state. Call `on_stop_point` before rolling back across a schema migration or when cluster/node infrastructure is failing. Call `on_resolve` once sync is `Healthy`/`Synced` and live traffic probes pass.

## Find your stack

Confirm five facts first:
1. **GitOps controller:** Argo CD vs Flux vs direct Helm CLI deploy (see [Kubernetes & Helm Guide](../../guides/k8s-helm/guide.md)).
2. **Three-repo boundary:** Was the last change a `Chart.yaml` version bump or a `values.yaml` edit in the environment repo, or an app image rebuild?
3. **Config architecture:** Does the service read runtime config from `values.yaml` / ConfigMap, a central config server (e.g., Spring Cloud Config), or build-time frontend `ARG`s?
4. **Schema migrations:** Does the app run startup or init-container DB migrations (Liquibase/Flyway/Alembic)?
5. **Blast radius:** Single replica (`replicas: 1`) outage or rolling partial degradation?

## First look: in the control panel

Read-only checks in Argo CD / Flux / cluster dashboard:
1. Check **Sync Status** (`Synced` vs `OutOfSync`) and **Health Status** (`Healthy`, `Progressing`, `Degraded`).
2. Open the **App Diff** in Argo CD to see which exact manifest fields diverge between Git and live cluster state.
3. Inspect the failing pod's **Events**, **Last State / Termination Reason** (`OOMKilled`, `Error`, `ImagePullBackOff`), and **Container Logs** (both current and `--previous`).
4. Check recent commits on the environment repo `main` branch (remember: auto-sync on `main` can deploy immediately without an approval gate).

## First look: MCP and CLI

Use read-only Kubernetes/GitOps MCP tools or read-only CLI commands:

```bash
# Argo CD / Flux status (read-only)
argocd app get <APP_NAME>
argocd app diff <APP_NAME>   # exit 0 = synced, 1 = drift found, 2 = error
# or for Flux:
flux get kustomizations -A
flux get helmreleases -A

# Kubernetes workload & event inspection (read-only)
kubectl -n <NAMESPACE> get deploy,rs,pods -o wide
kubectl -n <NAMESPACE> describe pod <POD_NAME>
kubectl -n <NAMESPACE> logs <POD_NAME> --previous --tail=100
kubectl -n <NAMESPACE> get events --sort-by=.lastTimestamp | tail -n 30   # events.k8s.io/v1 may leave lastTimestamp null; use --sort-by=.metadata.creationTimestamp if needed

# Helm history (read-only; Helm CLI / Flux HelmRelease only — Argo CD renders via
# `helm template` without release Secrets, so use `argocd app history <APP_NAME>` instead)
helm -n <NAMESPACE> history <RELEASE_NAME>
```

Check specifically for:
- **Init-container or startup migration logs** (Liquibase/Flyway lock or checksum errors).
- **Resource limits** (`resources: {}` missing limits → node-level OOM eviction; tight memory limit → `OOMKilled` exit code 137).
- **Readiness/liveness probe paths** (shallow `/ready` returning `200 OK` from local Nginx while upstream API/DB fails).

## Follow-up questions

- Did this release include a database schema migration (new `NOT NULL` column, dropped column, table rename, or Liquibase/Flyway changeset)?
- Was a manual `kubectl edit` / `kubectl patch` applied to the cluster recently (causing GitOps drift)?
- Did someone change `values.yaml` expecting an update that is actually controlled by a central config server or a frontend build-time `ARG`?

## Decision tree

1. **Pod is in `CrashLoopBackOff` right after a release with a DB migration?**
   - **STOP before rolling back** (`on_stop_point`). Check whether the migration already committed a non-backward-compatible schema change. Rolling back app code without a compatible schema leaves the old pods crashing too. Never edit or reorder already-applied migration changesets—ship a forward-fix migration or restore from verified DB snapshot if authorized.
2. **Pod is `ImagePullBackOff` or `ErrImagePull`?**
   - Verify the image tag/digest exists in the registry (check upstream CI build via [Red Build Triage](red-build-triage.md)) and verify `imagePullSecrets` / workload identity permissions.
3. **Pod is `OOMKilled` (Exit Code 137) or node is under `MemoryPressure`?**
   - Check container `resources.limits.memory` vs actual usage. If `resources: {}` is empty, a runaway pod can starve the node. Escalate node/cluster capacity exhaustion to `cloud/` or `linux-hosting/`.
4. **Pods show `1/1 Ready`, yet users get 5xx or stale/wrong-environment data?**
   - Check for a **shallow readiness probe** (local web server returns 200 without verifying upstream dependencies) and check **two-layer config precedence** (central config server overriding `values.yaml`, or frontend image built with dev `ARG`s).
5. **App is `OutOfSync` with no pod crashes (manual drift or invalid manifest)?**
   - Inspect `argocd app diff`. If valid hotfix drift, codify it in the GitOps repo via PR; if accidental manual edit, sync from Git after confirming it will not disrupt live traffic.
6. **App is `Healthy` in GitOps, but ingress/TLS/DNS or load balancer is failing?**
   - Hand off to `cloud/` (ALB/Ingress/WAF/DNS) or `linux-hosting/` playbooks.

## Look-alike traps

- **Blind `helm rollback` over a one-way DB migration:** Code rolls back cleanly, schema does not; old pods crash on missing/changed columns and make the outage worse.
- **Editing `values.yaml` when config lives elsewhere:** Backend reads from a central config server (Spring Cloud Config) that overrides Helm values, or a frontend SPA baked env vars at `docker build` time—redeploying `values.yaml` silently changes nothing.
- **Shallow readiness probe hiding a dead backend:** Nginx `/ready` returns `200 OK`, so Argo CD reports `Healthy` and the Service keeps routing traffic to pods that cannot reach the database or upstream API.
- **Single-replica production (`replicas: 1`):** Any pod restart, node drain, or failed readiness probe becomes an immediate full outage.
- **`resources: {}` (no CPU/memory limits):** Looks fine in dev; in prod a memory leak triggers node-wide OOM evictions across neighboring pods.
- **Auto-sync on environment `main` without approval:** Merging a quick `values.yaml` tweak to `main` deploys straight to production immediately, bypassing staging validation.

## Fix by profile

### Owner / Developer
- Open a PR to fix application bugs, forward-fix schema migrations, or correct `values.yaml` / central config / frontend build args.

### L2 (GitOps / Kubernetes operator)
`[CHANGE]` **Revert environment GitOps commit via PR (only after verifying DB migration compatibility)**
- Blast radius: Rolls back the targeted service manifest/chart version in that single environment after PR merge.
- Minimum profile: L2 (PR approver on environment repo)
- Action: Confirm no incompatible DB schema change was applied; revert the offending `Chart.yaml` or `values.yaml` commit via `git revert <SHA>` in the environment repo and let Argo CD/Flux sync cleanly.
- Undo: Revert the revert commit in the environment repo to re-apply the release once fixed.

`[CHANGE]` **Sync clean GitOps state after confirming diff is safe**
- Blast radius: Reconciles only the inspected Argo CD/Flux application against its Git target revision.
- Minimum profile: L2 (Argo CD/Flux sync permission)
- Action: Review `argocd app diff <APP_NAME>` line-by-line to confirm no unintended deletes/prunes, then trigger sync (`argocd app sync <APP_NAME>` without `--force` or `--prune` unless explicitly reviewed). Note: if the Application spec sets `spec.syncPolicy.automated.prune: true`, sync still prunes resources removed from Git even without the CLI flag.
- Undo: Revert the GitOps repo commit to the prior known-good revision and sync.

### L3 (Emergency mitigation)
`[CHANGE][BREAK-GLASS]` **Temporarily pause auto-sync during an active P1 containment**
- Blast radius: Suspends automated GitOps reconciliation for that single application until re-enabled.
- Minimum profile: L3 (with SRE `on_stop_point` and follow-up PR ticket logged)
- Action: Disable Argo CD auto-sync on the affected app only while coordinating a P1 forward-fix or DB recovery so the controller does not fight emergency containment; never scale production to `0` replicas.
- Undo: Reconcile the fix into the GitOps repo via PR and re-enable auto-sync immediately after recovery.

## Stop points

Trigger `on_stop_point` and escalate immediately if:
- A rollback is requested after a destructive or non-backward-compatible DB migration has already run.
- `argocd app diff` shows unexpected deletion/pruning of PVCs, databases, secrets, or ingress resources.
- Multiple unrelated apps go `Degraded` simultaneously (cluster control plane, CNI, node pool, or cloud LB issue → hand off to `cloud/`).
- Someone proposes `kubectl edit` directly in prod without a GitOps follow-up, or scaling production to `0` replicas.

## Validate

1. Confirm GitOps status is `Synced` and `Healthy` with zero unexpected diff.
2. Confirm all replicas are `Running` and `Ready` with zero restart increments over a 5-minute watch window.
3. Test an end-to-end user-facing endpoint (not just a shallow `/ready` probe) to verify upstream DB/API connectivity and correct environment config.
4. Call `on_resolve` and log the incident timeline.

## Output

Use the matching template:
- Internal notes: [Engineer Notes](../../templates/engineer-notes.md)
- Developer/owner update: [Owner Explanation](../../templates/owner-explanation.md)
- Escalation or post-incident review: canonical `sre/templates/escalation.md` or `sre/templates/rca.md`
