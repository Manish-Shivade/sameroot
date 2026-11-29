# Cloud Cross-Layer Correlation (Cause Chains)

Most cloud failures are an upstream provider event, inherited org policy, shared-hub network rule, or missing log in disguise. Always check in this order:
**Provider Health → Account/Billing State → Org Hierarchy (SCP/Policy/Deny) → Shared Network Hub / Private DNS → Audit/Flow Logs → Individual Resource**.

| Observed symptom | Downstream victim (often blamed) | Check these upstream causes first |
| --- | --- | --- |
| **Permission denied despite allowing role** | IAM role / User | 1. **Inherited org Deny** (AWS SCP, Azure Policy, GCP Org/IAM Deny policy).<br>2. **Permissions Boundary** or **Session Policy** capping the role.<br>3. **Resource-based policy** (S3/KMS/Key Vault/VPC Endpoint policy) explicitly denying access. |
| **Sudden cost spike** | Autoscaling / FinOps | 1. **Leaked credentials launching GPU/compute in unused regions** (check audit logs across ALL regions → `security-stop.md`).<br>2. **Runaway NAT Gateway / cross-AZ data transfer** or recursive Lambda/Cloud Function loop.<br>3. **Orphaned snapshots / unattached disks** or misconfigured log ingestion. |
| **VM unreachable / 502 / 504** | Guest OS / App | 1. **Provider regional/AZ outage** (Health Dashboard—remember it also degrades SaaS ops tools!).<br>2. **Account/billing suspension** powering off VMs.<br>3. **Host hardware maintenance / spot interruption** (System status check failed).<br>4. **Central hub firewall / NACL / Private DNS mismatch** (use provider path analyzer). |
| **"No evidence" in logs** | Monitoring / App | Confirm CloudTrail / Activity Log / VPC Flow Logs / LB Access Logs are actually enabled before drawing conclusions; state plainly when they are missing. |
