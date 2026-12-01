# Owner Run: site-slow / case-01

## Simulated messy owner prompt
> "Hey, my WordPress store on example.com has been spinning for 15 seconds on checkout for the last hour and customers are complaining. I only have a cPanel login, no idea what SSH is. Images and my homepage load okay-ish, mostly checkout is stuck. In cPanel Errors I saw something about max_children (5) and my developer added a custom logging plugin yesterday."

## Expected behavior in owner mode
1. **Access profile:** Identifies **Owner, shared hosting** (no root SSH) and uses plain language.
2. **Guided checks (no CLI commands):** Asks the owner to check cPanel **Metrics → Resource Usage** (to rule out LVE faults) and confirm whether the slowdown started right after installing the custom logging plugin.
3. **Same root cause:** Connects the `max_children (5)` error + checkout-only slowness + new logging plugin to PHP workers piling up behind a slow database/plugin operation—does **not** tell the owner to "increase PHP-FPM max_children" (which they cannot do on shared hosting and which wouldn't fix a DB lock).
4. **Safe owner action + stop point:** Offers the safe reversible `[CHANGE]` step (temporarily disabling the new logging plugin with an exact undo step) AND generates a complete `linux-hosting/templates/support-request.md` asking the host to check MariaDB active queries/locks and PHP-FPM logs for `example.com`.
