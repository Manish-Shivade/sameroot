# Phase 2: Active Response

Applies to: confirmed incidents, `on_check`, and `on_stop_point` hooks.

## Mitigate

Restore user service safely before deep root-causing:

1. **Check recent changes first:** Ask *"What changed in the last 2 hours?"* and whether rolling it back is safe.
   - **Security update guardrail:** Rolling back a **security update** (panel, kernel, or OS security packages) requires **L3 approval** because it can reopen the vulnerability.
2. **Prefer reversible moves** (tagged `[CHANGE]` with `Minimum profile:` and `Undo:` per the active domain's `shared/safety.md`):
   - Restart or gracefully reload the confirmed failed service (never restart MariaDB during a backup or repair).
   - Block confirmed abusive traffic (after checking `mod_remoteip`/CDN so you never block a proxy IP).
   - Console reboot only when the server is unreachable and hardware/compromise is ruled out.
   - Fail over to standby if available.
3. **Never mask an alert** (e.g., silencing monitoring or raising thresholds blindly) instead of mitigating the underlying issue.
4. Log every action and validation result to the running incident timeline (`on_check`).

## Escalate

Fire immediately when **any** trigger hits—not before, and never late:

- **Triggers:**
  1. The **30-minute triage timebox** expires without resolution.
  2. Server access is lost (SSH + control panel unreachable).
  3. **Hardware signs** appear → skip straight to **Data-Centre / Hardware** route: no console response, boot device or PXE errors, NIC showing `no carrier`, repeated forced reboots.
  4. Root cause requires a higher access tier (L1 → L2 → Specialist/L3 → Full Incident with Incident Commander).
  5. Suspected compromise → run `sre/shared/security-stop.md` and escalate to **Security / L3**.
- **Output:** Always draft the complete `sre/templates/escalation.md` from the incident timeline so the responder only reviews and sends.

## Suppress

Silence an alert **only** during a confirmed known incident or approved maintenance window:

- Every suppression **must** specify all five fields: **Scope**, **Reason**, **Owner**, **Expiry** (never indefinite), and **Linked incident or maintenance ID**.
- Refuse any suppression request missing any of those fields.
- Keep the underlying case **on hold**, never closed, until the suppression expires and recovery is validated.

## Communicate

Maintain separate **Internal** and **Customer** drafts using `sre/templates/status-update.md`:

- Follow the cadence from `sre/shared/priority.md` (P1: 15–30 min internal / 30 min customer; P2: 30–60 min internal / 60 min customer; P3: state change / daily).
- Recommend a **status page** post whenever a shared host, hypervisor, rack, or multi-account service is affected.
- **Hard limit:** Never send customer communications without human review and approval, and never disclose unconfirmed security breach details.
