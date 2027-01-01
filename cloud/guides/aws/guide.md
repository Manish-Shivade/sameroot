# AWS Provider Guide

Based on: AWS Organizations, IAM, EC2, VPC, CloudTrail, Cost Explorer, AWS MCP Servers   Updated: 2027-01-01

## Identity

| Layer | AWS Service / Construct |
| --- | --- |
| **Org hierarchy** | Organization → Organizational Units (OUs) → Accounts |
| **Org guardrails** | Service Control Policies (SCPs), Resource Control Policies (RCPs), Control Tower controls |
| **Audit & Provider Health** | CloudTrail (org trail), AWS Health Dashboard (`health`) |
| **Network path & console** | VPC Reachability Analyzer, EC2 Serial Console, SSM Session Manager |
| **Cost & pricing** | Cost Explorer, Cost Anomaly Detection, AWS Pricing / Billing MCP servers |

## Health checks

| Check | Read-only CLI / MCP equivalent | Expected normal output |
| --- | --- | --- |
| **Provider health** | `aws health describe-events --region us-east-1 --filter eventStatusCodes=open` *(requires Business Support+, Enterprise Support, or Unified Operations — or legacy Business/Enterprise On-Ramp in GovCloud; Basic/Developer returns `SubscriptionRequiredException` — use the free console AWS Health Dashboard instead)* | No open regional/service events affecting target region |
| **Hierarchy SCPs** | `aws organizations list-parents --child-id <acct-or-ou>` then `aws organizations list-policies-for-target --target-id <acct-or-ou-or-root> --filter SERVICE_CONTROL_POLICY` *(walk up parent OUs and Root for inherited SCPs; run from the management account or a delegated administrator — normal member accounts return `AccessDeniedException`)* | Expected guardrails; check for explicit `Deny` statements |
| **Audit log lookup** | `aws cloudtrail lookup-events --region <region> --lookup-attributes AttributeKey=EventName,AttributeValue=<Event> --max-results 20` (pass the target or spiking region; `lookup-events` queries one region at a time) | Shows exact `userIdentity`, `sourceIPAddress`, `errorCode`, `awsRegion` |
| **EC2 status checks** | `aws ec2 describe-instance-status --instance-ids <i-id> --include-all-instances` | `InstanceState = running` and both `SystemStatus` and `InstanceStatus` = `ok` |
| **All-region cost check** | `aws ce get-cost-and-usage --time-period Start=<YYYY-MM-DD>,End=<YYYY-MM-DD> --granularity DAILY --metrics UnblendedCost --group-by Type=DIMENSION,Key=REGION Type=DIMENSION,Key=SERVICE` *(`End` is exclusive)* | Spend concentrated only in approved regions and services |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` vs `[CHANGE][BREAK-GLASS]`) |
| --- | --- | --- |
| `AccessDenied` with `explicit deny in a service control policy` | Parent OU/Org SCP blocks the action or region despite account `AdministratorAccess` | Confirm whether guardrail is intentional; request scoped IaC PR exemption (L3) |
| Sudden EC2/GPU spend in unused regions | Leaked static IAM access key (`AKIA...`) abused for mining | Run `sre/shared/security-stop.md` + `[CHANGE][BREAK-GLASS]` `aws iam update-access-key --access-key-id <key-id> --user-name <user-name> --status Inactive` immediately |
| `SystemStatus = impaired` on EC2 | Underlying AWS host hardware fault | Verify no ephemeral instance-store loss & Elastic IP attached, then Stop → Start (L2) |

## Pain points

- **Stop/Start vs. Reboot on EC2:** A `reboot` stays on the *same* unhealthy physical host; only a **Stop → Start** migrates EC2 to new host hardware (and releases non-Elastic public IPs and wipes instance-store volumes!).
- **CloudTrail is regional by default unless an Org/Multi-Region trail is enabled:** Always verify multi-region coverage when hunting a cost spike.
- **AWS Support plan changes (effective 1 Jan 2027):** Developer, Business, and Enterprise On-Ramp retired outside GovCloud (replaced by Business Support+, Enterprise Support, and Unified Operations); use the price-agnostic decision rule in `cloud/tools.md`.

## Version notes

- **AWS MCP Servers & AWS DevOps Agent (GA Mar 2026):** Treat DevOps Agent findings as leads to verify against raw CloudTrail/CloudWatch evidence before acting.

## References

- AWS MCP Servers: https://awslabs.github.io/mcp/servers
- AWS Health Dashboard: https://docs.aws.amazon.com/health/latest/ug/aws-health-dashboard-status.html
- AWS EC2 Status Check Troubleshooting: https://aws.amazon.com/premiumsupport/knowledge-center/system-reachability-check/
