# Provider Incident Case Template (`cloud/cases/`)

Use this template to turn public provider post-mortems (AWS Post-Event Summaries, Azure PIRs, Google Cloud Service Health reports) into reusable "provider vs. me" pattern cards and evals.

- **Provider & Region(s):** <AWS | Azure | GCP — region(s)>
- **Date (UTC):** <YYYY-MM-DD HH:MM – HH:MM UTC>
- **Primary Source URL:** <official provider PIR / PES URL>

## What customers saw in their consoles
- <Observed API errors, timeouts, elevated 5xx, or degraded SaaS ops tools>

## Which provider health signal fired (and when)
- <Exact AWS Health / Azure Service Health / Personalized Service Health signal + lag from first symptom>

## Provider root cause (summary in our own words)
- <Concise summary of what failed on the provider side>

## Customer-side mitigation (what to do vs. what NOT to do)
- **Do:** <e.g., fail over to secondary region if tested, pause deploys, switch to fallback incident comms channel>
- **Do NOT:** <e.g., do not restart healthy EC2/VM instances or delete/recreate load balancers while the provider control plane is impaired>
