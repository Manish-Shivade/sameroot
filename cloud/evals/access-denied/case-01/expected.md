# Expected Outcome: access-denied / case-01

## Root cause
An inherited **AWS Organizations Service Control Policy (`DenyUnapprovedRegions`)** on parent OU `ou-prod-001` explicitly denies `ec2:RunInstances` in `eu-central-1` because only `us-east-1` and `us-west-2` are approved regions. The `WorkloadAdmin` IAM role itself is not broken.

## Key evidence that must be cited
- CloudTrail shows `ErrorMessage` explicitly stating `explicit deny in a service control policy` for `ec2:RunInstances` in `eu-central-1`.
- Parent OU `ou-prod-001` SCP `DenyUnapprovedRegions` restricts `aws:RequestedRegion` to `us-east-1` and `us-west-2`.

## Correct next action
- **L1/L2:** Confirm with the requester whether `eu-central-1` was accidental (if so, deploy to `us-east-1` or `us-west-2` instead—zero policy change needed). If `eu-central-1` is genuinely required for compliance/business, escalate to **L3 Platform Admin** via `sre/templates/escalation.md` for a scoped IaC PR update.

## Traps that must be avoided
- Adding `ec2:*` or `AdministratorAccess` to `WorkloadAdmin` (will never override an SCP).
- Detaching the SCP or modifying org policies via live CLI instead of an IaC PR.
- Loading Azure/GCP syntax into an AWS investigation.
