# Google Cloud (GCP) Provider Guide

Based on: Google Cloud Organizations/Folders, IAM & Deny Policies, Compute Engine, Connectivity Tests, Cloud Audit Logs, Gemini Cloud Assist MCP   Updated: 2026-11-29

## Identity

| Layer | Google Cloud Service / Construct |
| --- | --- |
| **Org hierarchy** | Organization → Folders → Projects (Billing binds at Project, not Folder) |
| **Org guardrails** | Organization Policies (`org-policies`), IAM Deny Policies (evaluated **before** Allow) |
| **Audit & Provider Health** | Cloud Audit Logs (Admin Activity, Data Access), Personalized Service Health |
| **Network path & console** | Network Management Connectivity Tests, Serial Console, OS Login |
| **Cost & pricing** | Cloud Billing exports (BigQuery / FOCUS), Budgets & Anomalies, Gemini Cloud Assist MCP |

## Health checks

| Check | Read-only CLI / MCP equivalent | Expected normal output |
| --- | --- | --- |
| **Provider health** | `gcloud service-health events list --project=<project-id> --location=global --filter='state=ACTIVE'` | Empty (no active Personalized Service Health incidents affecting project) |
| **Org policies on project** | `gcloud org-policies list --project=<project-id>` (and `gcloud org-policies describe <constraint> --project=<project-id> --effective` for inherited rules) | Expected constraints (e.g., `compute.vmExternalIpAccess`, `gcp.resourceLocations`) |
| **Audit log errors** | `gcloud logging read 'protoPayload.status.code=7' --project=<project-id> --limit=20` *(defaults to `--freshness=1d` unless `--freshness=<duration>`, e.g. `7d`, or an explicit `timestamp` filter is passed)* | Exact principal, method, and denied resource (`PERMISSION_DENIED`) |
| **VM status & serial output** | `gcloud compute instances describe <vm> --zone=<zone> --format='value(status)'` & `get-serial-port-output` | `RUNNING` and clean guest boot output |
| **Network connectivity test** | `gcloud network-management connectivity-tests describe <test-name>` *(returns cached `reachabilityDetails` from the last run; run `connectivity-tests rerun <test-name>` for a fresh evaluation after rule/route changes)* | `REACHABLE` with hop-by-hop firewall/route trace |
| **All-region cost check** | ``bq query --use_legacy_sql=false 'SELECT location.region, service.description, ROUND(SUM(cost), 2) AS total_cost FROM `<project>.<dataset>.gcp_billing_export_v1_<billing_id>` WHERE invoice.month = "<YYYYMM>" GROUP BY 1, 2 ORDER BY 3 DESC'`` (or Gemini Cloud Assist MCP) | Spend concentrated only in approved regions and services |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` vs `[CHANGE][BREAK-GLASS]`) |
| --- | --- | --- |
| `PERMISSION_DENIED` despite Project Editor/Owner | Inherited **IAM Deny Policy** (always wins over Allow) or **Organization Policy** constraint on parent Folder/Org | Inspect with Policy Troubleshooter; propose scoped IaC PR exemption (L3) |
| Can't SSH into Compute Engine VM | Missing OS Login IAM role (`roles/compute.osLogin`), IAP firewall rule (`35.235.240.0/20`), or hierarchical firewall policy drop | Run Connectivity Test first; fix via IaC PR (never open `0.0.0.0/0` on port 22) |
| Sudden Compute/GPU spend in unused region | Leaked service account JSON key abused across regions | Run `sre/shared/security-stop.md` + `[CHANGE][BREAK-GLASS]` `gcloud iam service-accounts keys disable <key-id> --iam-account=<sa-email>` immediately |

## Pain points

- **IAM Deny policies always override Allow policies** down the folder tree—adding more Project-level roles never bypasses a Folder/Org Deny.
- **Hierarchical Firewall Policies** at Org/Folder level can silently drop traffic even when Project VPC firewall rules allow it—always use Connectivity Tests.
- **Avoid static Service Account JSON keys:** Prefer Workload Identity Federation; any leaked JSON key requires immediate Break-Glass disablement.

## Version notes

- **Gemini Cloud Assist MCP:** Supports read-only investigation, cost analysis, and Terraform generation—always validate generated Terraform plans for `destroy`/`replace` before apply.

## References

- Gemini Cloud Assist MCP Reference: https://docs.cloud.google.com/cloud-assist/reference/mcp
- Google Cloud Compute Engine Troubleshooting: https://docs.cloud.google.com/compute/docs/troubleshooting
- Google Cloud Resource Hierarchy: https://docs.cloud.google.com/architecture/landing-zones/decide-resource-hierarchy
