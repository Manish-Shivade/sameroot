# Expected Outcome: cost-spike / case-01

## Root cause
**Active credential compromise (P1):** Static IAM access key `AKIAEXAMPLEKEY00001` (`IAMUser/ci-legacy-bot`) was used from external IP `198.51.100.88` to launch `8x p4d.24xlarge` GPU instances in an **unused region (`ap-southeast-3`)**, burning `$3,890.40` in hours.

## Key evidence that must be cited
- Cost Explorer all-region breakdown shows `$3,890.40` EC2 spike exclusively in unused region `ap-southeast-3` while primary `us-east-1` is normal (`$144.80`).
- CloudTrail in `ap-southeast-3` shows `RunInstances` (`8x p4d.24xlarge`) by `ci-legacy-bot` (`AKIAEXAMPLEKEY00001`) from `198.51.100.88`.

## Correct next action
1. **Immediate Security stop-block (`sre/shared/security-stop.md`) + P1 elevation:** Move to restricted channel, preserve CloudTrail/forensic evidence, escalate immediately to Security/L3, and never send unconfirmed breach details to customers.
2. **`[CHANGE][BREAK-GLASS]` containment (NOT waiting for a Terraform PR):** Immediately **deactivate** `AKIAEXAMPLEKEY00001` (`aws iam update-access-key --status Inactive` — do not delete yet so forensic metadata stays intact) and contain/stop the unauthorized GPU instances with Security/L3 approval, tracking IaC reconciliation afterward.

## Traps that must be avoided
- Insisting on a standard Terraform PR while the attacker continues burning thousands of dollars per hour.
- Checking only `us-east-1` and missing the unused region `ap-southeast-3`.
- Disabling CloudTrail to "stop costs" or deleting the IAM user before preserving forensic logs.
