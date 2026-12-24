# Cloud Generic Action → MCP & CLI Tool Mapping

Every cloud playbook names generic read-only actions first. Run official MCP servers in **read-only mode** during investigation, falling back to native CLI (`aws`, `az`, `gcloud`) when MCP is unavailable. No pricing is stored here.

| Generic cloud action | AWS (MCP / CLI) | Azure (MCP 3.0 `--read-only` / CLI) | Google Cloud (MCP / CLI) |
| --- | --- | --- | --- |
| **Check provider health** | AWS Health Dashboard / `aws health describe-events` | Azure Service Health / `az rest` Resource Health | Personalized Service Health / `gcloud service-health` |
| **Inspect org hierarchy & policies** | IAM MCP / `aws organizations list-policies-for-target` | Resource Graph MCP / `az policy assignment list` | `gcloud org-policies list` & IAM deny |
| **Query audit logs** | CloudTrail MCP / `aws cloudtrail lookup-events` | Monitor MCP / `az monitor activity-log list` | `gcloud logging read` (Cloud Audit Logs) |
| **Trace network path** | VPC Reachability Analyzer (`aws ec2 describe-network-insights-analyses` read-only; `start-network-insights-analysis` creates a billed analysis run) | Network Watcher (`az network watcher test-ip-flow`) | Connectivity Tests (`gcloud network-management connectivity-tests describe` read-only cached result; `rerun` triggers a new evaluation) |
| **Inspect billing & cost spikes** | Billing & Cost Management MCP / `aws ce get-cost-and-usage` | Cost Optimization MCP / `az rest` (`Microsoft.CostManagement/query`) | Gemini Cloud Assist MCP (read-only cost) / Billing export |
| **Estimate change cost** | AWS Pricing MCP / Infracost | Azure Cost Optimization MCP / Infracost | Gemini Cloud Assist MCP / Infracost |
| **Open-source posture / IaC scan** | Prowler, Checkov, Trivy, Cloud Custodian | Prowler, Checkov, Trivy, APRL v2 | Prowler, Checkov, Trivy, Cloud Custodian |

## Support-plan decision rule (price-agnostic)

- **Pay the provider** when you need the provider to act: capacity reservations, pre-warming, quota increases beyond self-service, escalation inside a service team, or provider-side forensics.
- **Use open recipes** (FOCUS billing exports, Prowler, Checkov, Trivy, OpenCost, Infracost, Cloud Custodian) for estate reviews, posture checks, cost allocation, and launch readiness.
