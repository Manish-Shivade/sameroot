---
name: windows-hosting
description: Troubleshoot Windows hosting servers (Windows Server 2019/2022/2025, IIS 10,
  Plesk for Windows, SQL Server, RDP/RDS, Windows DNS, Hyper-V). Use for "can't RDP",
  "RDS licensing", "server slow", "IIS 503 / app pool stopped", "SQL Server high memory",
  or "C: drive full". Implements the four SRE hooks under the root SKILL.md router.
---

# Windows Hosting Domain Router

Called by the root `SKILL.md` for Windows hosting tickets and alerts. Defer incident wrapping (timeline, priority, escalation, RCA, security stop-block) to `../sre/`.

## Routing steps

1. **Auto-detect pasted technical input:** If the input is pasted PowerShell/CMD output, Event Viewer XML/text, or a monitoring alert, skip steps 2–3 and go straight to step 4.
   - Use **engineer voice** with a **one-line plain summary** after every finding.
   - Keep **action permissions read-only** until access level (L2/L3 vs. VPS owner) and management scope (Managed vs. Unmanaged) are confirmed.
2. **Identify access and management scope (plain language):** Ask:
   > "Can you log in with Administrator RDP/console, or only a hosting panel like Plesk? Also, is this server managed by your host or self-managed?"
   - Unsure → default to **Owner, Plesk-only (safest)**.
3. **Identify the symptom:** Ask:
   > "What happened? Share the exact error message, what you're seeing, or the task you're trying to do."
4. **Load domain shared rules (mandatory):**
   - `windows-hosting/shared/profiles.md`
   - `windows-hosting/shared/safety.md`
   - `windows-hosting/shared/correlation.md`
   - Plus `sre/shared/hooks.md` and `sre/shared/security-stop.md`.
5. **Route to the matching playbook:**
   - RDP refused, 60-minute disconnects, licensing/grace period, User Profile hang → `windows-hosting/playbooks/tickets/cant-rdp.md`
   - Server slow, high CPU/RAM, IIS 503/app pools stopped, SQL Server memory pressure, `C:\` disk full → `windows-hosting/playbooks/alerts/server-slow.md`
   - No match → run `windows-hosting/playbooks/alerts/server-slow.md` read-only first-look checks.
6. **Voice toggle:** `"Explain that"` at any point switches the rest of the session to **owner voice**.
