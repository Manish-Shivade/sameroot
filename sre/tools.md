# Generic Action → Tool Mapping

The SRE skills stay tool-agnostic and never hardcode SaaS pricing or vendor workflows. Map each generic action to whichever platform your team uses (ideally via MCP or API).

| Generic SRE action | Typical platform mapping |
| --- | --- |
| **Open triage record / incident** | PagerDuty Incident, incident.io `/inc`, Rootly `/rootly`, Better Stack Incident, Jira Service Management, OneUptime |
| **Post to incident timeline** | Dedicated incident Slack/Teams channel, PagerDuty Timeline, incident.io timeline, Keep alert thread |
| **Set timebox / cadence reminder** | Slack `/remind`, PagerDuty/incident.io update timer, Better Stack escalation timer (or turn-based elapsed time in chat mode) |
| **Page / escalate to L2 or Specialist** | PagerDuty escalation policy, incident.io on-call schedule, Better Stack on-call, Grafana Cloud IRM |
| **Suppress alert (scoped + expiry)** | PagerDuty maintenance window, Better Stack silence, Keep suppression rule, Grafana Cloud IRM silence |
| **Publish customer status update** | Better Stack Status Page, OneUptime Status Page, incident.io Status Page, Atlassian Statuspage |
| **Track RCA actions / fleet campaigns** | Linear issues, Jira Service Management tickets, GitHub Issues |
| **Automated telemetry investigation** | HolmesGPT, OpenSRE, Keep enrichment |

## Deprecation cautions (do not use as defaults)

- **Opsgenie:** Stopped new sales on 4 June 2025 and shuts down on 5 April 2027.
- **Grafana OnCall OSS:** Entered maintenance mode in March 2025; use Grafana Cloud IRM or an actively maintained open-source alternative instead.
