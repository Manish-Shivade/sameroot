# Kubernetes, Helm & GitOps Guide

Based on: Kubernetes 1.29+, Helm 3, Argo CD 2.11+, and Flux v2 official documentation (2026)
Updated: 2026-11-28

## Identity

- **Scope:** Container workload delivery, Helm chart packaging, and GitOps continuous reconciliation (Argo CD / Flux) bridging app repos and environment repos.
- **Three-repo boundary:**
  1. **App repo:** Builds immutable container image (`@sha256:...` or semver tag) and publishes versioned Helm chart.
  2. **Environment / GitOps repo:** Declares desired state per environment via `Chart.yaml` version bumps and `values.yaml` overrides.
  3. **Platform IaC repo:** Provisions the underlying cluster, node pools, ingress controllers, and managed databases.

## Health checks

Read-only inspection commands:

```bash
# GitOps reconciliation status
argocd app list
argocd app get <APP_NAME>
argocd app diff <APP_NAME>   # exit 0 = synced, 1 = drift found, 2 = error
# Flux equivalent:
flux get all -A

# Workload, rollout, and pod diagnostics
kubectl -n <NS> get deploy,rs,pods,hpa,pdb -o wide
kubectl -n <NS> rollout status deploy/<DEPLOY> --timeout=10s
kubectl -n <NS> describe pod <POD_NAME>
kubectl -n <NS> logs <POD_NAME> --previous --tail=100
kubectl -n <NS> get events --sort-by=.lastTimestamp | tail -n 25   # events.k8s.io/v1 may leave lastTimestamp null; use --sort-by=.metadata.creationTimestamp if needed

# Helm release history (read-only; Helm CLI and Flux HelmRelease only — Argo CD runs
# `helm template` without release Secrets, so use `argocd app history <APP_NAME>` instead)
helm -n <NS> list
helm -n <NS> history <RELEASE>
```

## Common failures

- **`CrashLoopBackOff` on startup DB migration:** Liquibase/Flyway/Alembic migration fails on checksum mismatch, lock table contention, or incompatible schema; rolling back app code without checking DB state keeps old pods crashing.
- **`OOMKilled` (Exit Code 137):** Container exceeds `resources.limits.memory`, or missing limits (`resources: {}`) cause node-level OOM evictions.
- **`ImagePullBackOff` / `ErrImagePull`:** Tag does not exist (upstream CI failed), registry rate limit hit, or expired `imagePullSecrets` / workload identity binding.
- **`OutOfSync` drift:** Manual `kubectl edit`/`patch` in the cluster, mutating webhooks modifying manifests, or Helm chart rendering differences.
- **Two-layer config override:** Editing Helm `values.yaml` has no effect because a central config server (e.g., Spring Cloud Config) overrides the property at runtime, or a frontend SPA baked env vars at `docker build` time.

## Pain points

- **Shallow readiness probes:** A probe hitting local Nginx `/ready` returns `200 OK` even when the upstream API or database is unreachable, keeping broken pods in Service endpoints.
- **Single-replica production (`replicas: 1`):** Leaves zero redundancy during rolling updates, pod crashes, or node maintenance; pair `replicas >= 2` with a `PodDisruptionBudget`.
- **Auto-sync on environment `main`:** Without branch protection or PR approval gates, any merge to `main` deploys directly to production within minutes.
- **One-way schema migrations:** Never reorder or modify already-applied migration changesets. Design schema changes using expand-and-contract so rollbacks remain safe.

## Version notes

- **Kubernetes 1.29–1.31+:** Native sidecar containers (`initContainers` with `restartPolicy: Always`) stabilize startup ordering for auth proxies and log shippers; PDB `unhealthyPodEvictionPolicy` prevents stuck node drains.
- **Argo CD 2.11+ & Flux v2:** Prefer server-side apply for large CRDs and explicit `ignoreDifferences` only for verified controller-mutated fields—never blanket-ignore spec drift.

## References

- Kubernetes debugging workloads: `https://kubernetes.io/docs/tasks/debug/debug-application/`
- Helm documentation: `https://helm.sh/docs/`
- Argo CD documentation: `https://argo-cd.readthedocs.io/en/stable/`
- Flux documentation: `https://fluxcd.io/flux/`
