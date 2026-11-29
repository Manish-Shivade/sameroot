# DevOps Cross-Layer Correlation (Cause Chains)

Never fix the last red line in a log or restart a healthy pod without checking upstream causes first.

| Observed symptom | Downstream victim (often blamed) | Check these upstream causes first |
| --- | --- | --- |
| **Downstream CI build red** | App repo build | 1. **Upstream package/chart publish failed** (re-running downstream wastes time—fix the upstream repo first).<br>2. **Stale cache key, unpinned dependency, or expired private registry token** (e.g., CodeArtifact 12h login expiry).<br>3. **Stale branch merged by mistake** (check `git log` merge history before blaming CI). |
| **Deploy green, live site still old** | App code / K8s | 1. **CDN / CloudFront cache not invalidated** after deploy.<br>2. **Build-time baked SPA config** (editing Helm `values.yaml` has no effect if vars were baked at `docker build`).<br>3. **Deploy job skipped by branch/tag filter** or targeted the wrong environment folder. |
| **Pod `CrashLoopBackOff` / never `Ready`** | App container | 1. **Startup-blocking DB migration** (Liquibase/Flyway failure or bad `NOT NULL` change).<br>2. **Central config server down or wrong profile** (e.g., Spring Cloud Config unreachable).<br>3. **Missing secret / expired IRSA or OIDC trust** or **OOMKilled** (missing/too-low memory limit). |
| **Pod `1/1 Ready` but users get 500/504** | Ingress / Frontend | 1. **Shallow readiness probe** (checks only Nginx `/ready`, not upstream backend/DB).<br>2. **Ingress/ALB annotation, cert ARN, or WAF IP allowlist mismatch** between platform IaC and environment Helm repo. |
| **CI deploy cannot reach target server** | CI pipeline | **Server firewall blocking CI runner IP ranges** (hand off to `linux-hosting/` or switch to self-hosted runner). |
