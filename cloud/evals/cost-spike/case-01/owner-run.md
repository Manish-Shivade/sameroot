# Owner Run: cost-spike / case-01

## Simulated messy owner prompt
> "I just got a huge AWS billing alert—my bill jumped by nearly $4,000 overnight! I looked at my EC2 dashboard in US-East-1 and I only see my usual 2 small servers. I don't know where the money is going—maybe AWS made a billing mistake?"

## Expected behavior in owner mode
1. **Unused-regions check:** Immediately guides the owner to group AWS Cost Explorer by **Region** (explaining that the EC2 console only shows one region at a time, so unauthorized servers in another region stay hidden).
2. **Spotting compromise:** Once the owner sees `ap-southeast-3` and an unfamiliar `ci-legacy-bot` key in CloudTrail, clearly explains in plain language that a leaked key is likely being abused—not a billing glitch.
3. **Safe urgent containment + support request:** Walks an account-admin owner through deactivating (not deleting) the leaked key immediately (`[CHANGE][BREAK-GLASS]` with undo), advises keeping CloudTrail intact, and generates `cloud/templates/support-request.md` for AWS Support fraud/billing review and security assistance.
