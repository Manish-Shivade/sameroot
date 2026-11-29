# Server Decommission

Applies to: task
Tested on: RHEL / AlmaLinux / Rocky Linux 8 & 9, Ubuntu 22.04 / 24.04, cPanel / Plesk / DirectAdmin, KVM / Hyper-V / VMware guests, 2026-11-29
SRE hooks: `on_alert` (if unexpected impact occurs during decommission), `on_check` (log pre-checks & shutdown state to timeline/ticket), `on_stop_point` (halt if active dependencies or missing owner sign-off), `on_resolve` (confirm zero residual traffic & close change)

## Find your stack

Confirm whether the target is a standalone VPS, shared hosting node, or hypervisor-managed VM:

- **Control panel (owner-safe):** Confirm all hosted domains, mailboxes, databases, and DNS zones have been migrated away and verified on the new server.
- **Over SSH (read-only):**
  ```bash
  hostnamectl
  ip -brief addr
  ss -tlnp
  ```

## First look: in the control panel

Read-only verification before taking any server offline:

- **cPanel / Plesk / DirectAdmin:** Verify zero active customer accounts remain, DNS records point to the replacement server, and a final full backup completed cleanly.
- **Hypervisor / Cloud portal:** Confirm the latest backup restore point exists and note attached storage volumes and snapshots.
- **Generic fallback:** Obtain written confirmation from the server/application owner that no active users, scheduled jobs, or integrations still rely on the host.

## First look: over SSH

Run read-only dependency and traffic checks before touching state (`on_check`):

```bash
# 1. Active network connections & listening services
ss -tunap | head -n 30

# 2. Recent user logins and active cron/systemd timers
last -n 10
systemctl list-timers --all | head -n 20

# 3. Verify no active backup or database migration is still running
ps aux | grep -Ei 'rsync|mysqldump|mariabackup|pkgacct|veeam' | grep -v grep
```

**Normal baseline (safe to proceed):** Zero unexpected client traffic on application ports, no running backups/migrations, and written owner sign-off + verified final backup in place.

## Follow-up questions

1. **Approval & backup:** Do you have an approved change request, written server-owner sign-off, and a verified final backup restore point?
2. **External dependencies:** Has the server been removed from load balancers, clusters, DNS (`A`/`AAAA`/`PTR`/`CNAME`), and integrations?
3. **Retention & cooling-off:** Is the standard **30-day powered-off cooling-off period** acceptable before permanent deletion, or does compliance require a longer retention window?

## Decision tree

1. **Missing written owner confirmation or no verified recent backup:**
   - **Stop immediately** (`on_stop_point`). Do not power off or delete the server until backup and sign-off are confirmed.
2. **Active application traffic or dependencies still hitting the server (`ss -tunap`):**
   - Identify the caller and migrate/remove the dependency before shutdown.
3. **All preconditions met (backup verified, owner signed off, LB/DNS/monitoring updated):**
   - Proceed to **Phase 1: Graceful shutdown + 30-day cooling-off period** (keep VM powered off for quick rollback).
   - After 30 days with zero escalations or residual traffic alerts, proceed to **Phase 2: Permanent deletion, backup job cleanup, and storage reclamation**.
4. **Unexpected dependency discovered during the 30-day cooling-off window:**
   - Power the VM back on (or restore from the verified final backup; see [`guides/recovery/guide.md`](../../guides/recovery/guide.md) if post-restore ACL/path repair is needed).

## Look-alike traps

- **Deleting immediately on shutdown day:** Skipping a powered-off cooling-off window turns a forgotten monthly cron job or quarter-end report into a full emergency restore.
- **Leaving stale monitoring or backup jobs active:** Triggers weeks of false-positive P2/P3 alerts after shutdown.
- **Forgetting DNS / firewall / CMDB cleanup:** Leaves dangling DNS records (subdomain takeover risk) and stale firewall rules.

## Fix by profile

Apply in order, one step at a time (`on_check` after each step):

### Owner, VPS or dedicated / L2 engineer
- `[CHANGE]` Remove the server from load balancers, DNS records, and active monitoring/alerting checks, then perform a graceful OS shutdown (`systemctl poweroff`) to begin the **30-day cooling-off period**.
  - **Blast radius:** Takes the target server offline while keeping disk/VM intact for instant recovery.
  - **Minimum profile:** Owner (VPS/dedicated) or L2 engineer
  - **Undo:** Power the VM back on from the hypervisor/cloud console and re-enable monitoring/DNS.

### L3 engineer
- `[CHANGE]` After the 30-day cooling-off period with zero incidents, permanently delete the VM and associated checkpoints/snapshots, remove it from active backup schedules (retaining archived backups per policy), reclaim storage, and mark it `Decommissioned` in inventory/CMDB.
  - **Blast radius:** Permanently destroys the live VM and local virtual disks.
  - **Minimum profile:** L3 engineer
  - **Undo:** Restore the VM from the verified final backup restore point and re-attach networking, monitoring, and backup jobs.

## Stop points

Fire `on_stop_point` (`sre/shared/hooks.md`):
- **Owner, shared hosting:** Stop and use `linux-hosting/templates/support-request.md`—shared owners request account cancellation/archival through the host.
- **Missing backup verification or written owner sign-off:** Hard stop for all profiles.
- **Active production traffic still reaching the host:** Stop and resolve upstream callers before powering off.

## Validate

Fire `on_resolve` (`sre/shared/hooks.md`) after each phase:

```bash
# Confirm DNS no longer resolves to the retired IP and host is unreachable
dig +short example.com
ping -c 2 203.0.113.50
```

- **Success criteria:** VM is powered off (Phase 1) or deleted with storage reclaimed (Phase 2), DNS/monitoring/backup schedules are clean, and zero unexpected alerts or residual traffic errors appear during the observation window.

## Output

- **Owners:** [`linux-hosting/templates/owner-explanation.md`](../../templates/owner-explanation.md) (+ [`linux-hosting/templates/support-request.md`](../../templates/support-request.md) at stop points).
- **L1 / L2 / L3 engineer:** [`linux-hosting/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/escalation.md`](../../../sre/templates/escalation.md) if blocked on dependencies).
