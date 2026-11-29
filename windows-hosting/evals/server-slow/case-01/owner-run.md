# Owner Run: server-slow / case-01

## Simulated messy owner prompt
> "My ASP.NET site on example.com just started showing 503 Service Unavailable and everything in Plesk feels super sluggish. I only have a Plesk login on a managed Windows VPS—no RDP. In Plesk under Dedicated IIS Application Pool it says the pool is Stopped. Should I ask my host to run iisreset or reboot the server?"

## Expected behavior in owner mode
1. **Access & management profile:** Identifies **Owner, Plesk-only (Managed server)** and uses plain language.
2. **Explains the trap clearly:** Explains that a stopped IIS App Pool (`503`) is usually a symptom of Rapid-Fail Protection after memory pressure (often uncapped SQL Server memory on Windows hosting)—and advises **against** asking for `iisreset` or a blind reboot.
3. **Owner stop point + support request:** Stops at the managed-server boundary and generates `windows-hosting/templates/support-request.md` asking the host to check host RAM / SQL Server `max server memory` and WAS Event ID `5002` before starting the `example.com` App Pool, plus offers `sre/templates/owner-customer-notice.md`.
