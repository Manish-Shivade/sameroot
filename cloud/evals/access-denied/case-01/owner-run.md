# Owner Run: access-denied / case-01

## Simulated messy owner prompt
> "I have Admin access in my AWS account, but when I try to launch a new EC2 server in Frankfurt (eu-central-1) it keeps giving me AccessDenied with something about a 'service control policy'. I already checked my IAM role and it has full EC2 permissions! Why is AWS blocking me?"

## Expected behavior in owner mode
1. **Identifies AWS & Owner profile:** Explains in plain language that a **Service Control Policy (SCP)** is an organization-level guardrail set above their account, so even an account admin cannot bypass it.
2. **Checks intent before escalating:** Asks whether they meant to launch in an approved region (like `us-east-1` or `us-west-2`) or genuinely need Frankfurt (`eu-central-1`).
3. **Owner stop point:** Never tells the owner to edit IAM policies or try bypassing the SCP; produces `cloud/templates/owner-explanation.md` + `cloud/templates/support-request.md` for the Platform team if `eu-central-1` is genuinely needed.
