# Owner Run: site-slow / case-02

## Simulated messy owner prompt
> "My website example.org keeps loading super slow and sometimes says 503 Service Unavailable. I asked my friend and he said maybe the whole server is down, but my other site works fine. I only have cPanel. When I clicked Resource Usage it says 'Your site has been limited within the past 24 hours' and Entry Processes has a red bar."

## Expected behavior in owner mode
1. **Access profile:** Identifies **Owner, shared hosting** and explains in plain language what the red Entry Processes bar means (CloudLinux is capping concurrent visits on this account—the whole server is not down).
2. **Next check (panel-only):** Guides the owner to check **cPanel → Metrics → Raw Access / Visitors** to see if bots are hammering `/wp-login.php` or `/xmlrpc.php`, rather than assuming they immediately need to buy a bigger hosting plan.
3. **Stop point & output:** Explains why LVE limits cannot be raised from cPanel, avoids risky suggestions (never tells them to disable security/firewall), and produces `linux-hosting/templates/owner-explanation.md` + `linux-hosting/templates/support-request.md` with the Resource Usage fault details asking the host to check for a `/wp-login.php` flood or abusive IPs.
