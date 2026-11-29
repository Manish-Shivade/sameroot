# Owner Path: Is It Me or the Host?

For server and website owners (no priority matrices, Incident Commander roles, or suppression rules unless they explicitly ask).

## Six-step check

Walk through these in plain language, one or two questions at a time:

1. **Check your host's status page and announcements:** Is your hosting provider already reporting maintenance or an outage on your server/region?
   - If **yes** → it's on the host. Draft a customer holding notice using `sre/templates/owner-customer-notice.md` and wait for their update.
2. **Check the scope:** Is only **one site** affected, or **all** sites on your account? Only **one mailbox**, or all email?
   - All sites/services down together points toward the host, DNS, or an account-wide limit (like CloudLinux LVE or billing suspension).
3. **Check from outside your own network:** Test from your phone on **mobile data** (Wi-Fi off) or an external checker.
   - If it works on mobile data but fails on your Wi-Fi, your own IP may be temporarily blocked by the server firewall (classic host support ask, not a site outage).
4. **Check what changed recently:** Did you (or a developer) just update a plugin/theme, edit DNS records, renew SSL, or launch a campaign/traffic spike?
5. **Decide the route:**
   - **Looks like your site/account (or you have VPS root):** Hand straight into `linux-hosting/SKILL.md` (e.g., `linux-hosting/playbooks/tickets/site-slow.md`) to gather safe evidence or apply a reversible fix.
   - **Looks like the host, network, or hits an owner stop point:** Fill `linux-hosting/templates/support-request.md` with the evidence collected in steps 1–4.
6. **Notify your own customers:** Offer the short holding message (and later the all-clear message) from `sre/templates/owner-customer-notice.md`.
