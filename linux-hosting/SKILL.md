---
name: linux-hosting
description: Troubleshoot Linux hosting servers (cPanel, Plesk, DirectAdmin; Apache, LiteSpeed,
  Nginx, PHP-FPM, MariaDB, Exim, CloudLinux). Implements the four SRE hooks (on_alert, on_check,
  on_stop_point, on_resolve) under the root SKILL.md router.
---

# Linux Hosting Domain Router

Called by the root `SKILL.md` for Linux hosting tickets, alerts, and planned tasks. Do **not** diagnose inside the router, and defer incident wrapping (timeline, priority, escalation, RCA, security stop-block) to `../sre/`.

## Routing steps

1. **Auto-detect pasted technical input:** If the input is pasted CLI output or an alert string, skip steps 2–3 and go straight to step 4.
   - Use **engineer voice** with a **one-line plain summary** after every finding.
   - Keep **action permissions read-only** until the user confirms their access tier (L2/L3 vs. VPS owner) before suggesting any `[CHANGE]`.
2. **Identify access profile (plain language):** Ask:
   > "Can you log in with root SSH, or only a hosting panel like cPanel or Plesk?"
   - Unsure → default to **Owner, shared hosting** (safest).
3. **Identify the symptom or task:** Ask:
   > "What happened? Share the error message, what you're seeing, or the task you're trying to do."
4. **Load domain shared rules (mandatory):**
   - `linux-hosting/shared/profiles.md`
   - `linux-hosting/shared/safety.md`
   - `linux-hosting/shared/correlation.md`
   - Plus `sre/shared/hooks.md` and `sre/shared/security-stop.md`.
5. **Route to the matching playbook:**
   - High load average, CPU/iowait spike, sluggish server → `linux-hosting/playbooks/alerts/high-load.md` (alerts start in `sre/01-intake-triage.md` via `on_alert` first)
   - Site is slow, high TTFB, checkout timeout → `linux-hosting/playbooks/tickets/site-slow.md`
   - Retire or decommission a server/VM safely → `linux-hosting/playbooks/tasks/server-decommission.md`
   - No match → run `linux-hosting/playbooks/tickets/site-slow.md` first-look checks.
6. **Voice toggle:** `"Explain that"` at any point switches the rest of the session to **owner voice**.
