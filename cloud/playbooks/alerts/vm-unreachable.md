# Cloud VM Unreachable (Health, Path Trace & Console)

Applies to: alert
Tested on: AWS EC2, Azure Virtual Machines, Google Cloud Compute Engine, 2026-11-29
SRE hooks: `on_alert` (verify from 2nd vantage point, check provider health & blast radius, open timeline), `on_check` (log status/path/console checks), `on_stop_point` (escalate provider/console/hardware issues), `on_resolve` (validate reachability & close)

## Find your stack

Identify the single cloud provider (`cloud/SKILL.md`) and load **only** that provider's guide (`aws`, `azure`, or `gcp`):

- **Console (owner-safe):** Note the VM ID/name, region/zone, power state (`running`/`stopped`/`deallocated`), status checks, and whether the VM is behind a load balancer or bastion.

## First look: in the control panel

Always check in this exact order before touching the VM:

1. **Provider Health Dashboard:** Check AWS Health, Azure Service Health, or Google Cloud Personalized Service Health for active regional/AZ events (and match against `cloud/cases/`).
2. **Account / Billing state:** Confirm the VM wasn't powered off or suspended due to a billing or account-status change.
3. **VM Status Checks & Boot Diagnostics / Serial Console:** Separate **provider host hardware failure** (System status check failed) from **guest OS failure** (Instance status check failed, kernel panic, or full disk).

## First look: MCP and CLI

Run read-only checks via the active provider's MCP server (`--read-only`) or CLI (`on_check` appends summary to `sre/templates/incident-timeline.md`):

1. **Evidence check:** Confirm VPC Flow Logs, LB access logs, and serial/boot diagnostics are enabled (flag any missing telemetry explicitly).
2. **Check VM power state, host status checks, and recent audit events** (host maintenance, spot interruption, auto-recovery, or manual stop).
3. **Run the provider's native path analyzer** instead of guessing firewall rules:
   - AWS: VPC Reachability Analyzer | Azure: Network Watcher IP Flow Verify | GCP: Connectivity Tests.
4. **Inspect Serial Console / Boot Diagnostics** to see if the guest OS is stuck in emergency mode, UEFI/Recovery, or kernel panic.

## Follow-up questions

1. **Blast radius:** Is only one VM unreachable, or multiple VMs in the same subnet/AZ/region?
2. **Recent changes:** Was there a security group/NSG/route-table edit, kernel/OS patch, or Terraform apply in the last 2 hours?
3. **Stateful warning:** Does this VM use local ephemeral/instance-store disks or an unreserved public IP that would change on stop/start?

## Decision tree

Follow `cloud/shared/correlation.md`:

1. **Provider Health Dashboard shows an active regional/AZ outage:**
   - Do **not** blindly restart healthy VMs while the provider control plane is impaired. Follow `cloud/cases/` customer-side mitigation, switch incident comms to a fallback channel outside that provider if needed, and keep stakeholders updated (`sre/02-active-response.md`).
2. **System / Host status check failed (underlying provider hardware fault):**
   - Open the active provider guide ([`guides/aws/guide.md`](../../guides/aws/guide.md), [`guides/azure/guide.md`](../../guides/azure/guide.md), or [`guides/gcp/guide.md`](../../guides/gcp/guide.md)). Verify instance-store/IP impact, snapshot disks if needed, and stop/start (or redeploy on Azure) to migrate to healthy host hardware.
3. **Path analyzer shows traffic blocked by Security Group / NSG / NACL / Hub Firewall / Route Table:**
   - Fix the specific rule via IaC PR (`[CHANGE]`) — **never** open `0.0.0.0/0` on SSH/RDP/DB ports.
4. **Network path is clear, System check passed, but Guest OS fails (kernel panic, SSH/RDP down, `C:\` or `/` full):**
   - Hand off guest-OS troubleshooting to `linux-hosting/` or `windows-hosting/` via Serial Console / SSM Session Manager / Azure Run Command.

## Look-alike traps

- **Provider regional outage hitting your ops tools too:** Check provider health first and keep a fallback comms channel ready.
- **Account/billing suspension:** A stopped VM is not always a crash—check audit logs and billing state.
- **Stop/Start data & IP loss:** Stopping a cloud VM wipes ephemeral instance-store volumes and releases non-static public IPs—always check before stopping.
- **Hub firewall or hierarchical policy block:** Workload NSG/Security Group allows port 22/3389, but a central hub firewall or folder-level policy drops it.

## Fix by profile

Apply only after evidence confirms the exact branch (`on_check` after each step; P1–P2 active outages bypass blocking cost checks per `cloud/shared/safety.md`):

### Owner, account admin / L2 operator
- `[CHANGE][BREAK-GLASS]` When a provider **System/Host status check** has failed on a P1/P2 VM (after confirming no ephemeral instance-store data loss and recording static/elastic IP status), perform a clean **Stop → Start** (AWS/GCP) or **Redeploy** (Azure) to move the VM onto healthy underlying hardware.
  - **Blast radius:** Migrates that single VM onto a new host (brief downtime; wipes instance-store/temporary disks and releases non-static public IPs, while preserving attached persistent disks).
  - **Minimum profile:** Owner (account admin) or L2 operator
  - **Undo:** Restore from pre-change disk snapshot if guest OS fails to boot on the new host.
- `[CHANGE]` When the native path analyzer proves a missing Security Group / NSG / firewall rule or route, propose a least-privilege IaC PR diff scoped only to the required source CIDR and port (never `0.0.0.0/0` for admin ports).
  - **Blast radius:** Scoped to that single security rule/route.
  - **Minimum profile:** Owner (account admin) or L2 operator
  - **Undo:** Revert the IaC PR and apply.

### L3 platform admin
- `[CHANGE]` If a guest OS is unbootable due to a broken kernel/fstab/disk, snapshot the root volume first, detach it, attach it to a healthy rescue VM in the same AZ, repair the config, and reattach—all tracked via IaC reconciliation afterward.
  - **Blast radius:** Affects only the single impaired VM; snapshot guarantees full rollback.
  - **Minimum profile:** L3 platform admin
  - **Undo:** Detach modified volume and create a replacement volume from the pre-change snapshot.

## Stop points

Fire `on_stop_point` (`sre/shared/hooks.md`):
- **Owner, console read-only / L1 engineer:** Stop after checking Provider Health, status checks, and path analyzer; hand off via `cloud/templates/support-request.md` or `sre/templates/escalation.md`.
- **Provider regional outage or lost console/management plane access:** Escalate via `sre/templates/escalation.md` and open a provider support case.
- **Unknown audit-log activity stopped/modified the VM:** Run `sre/shared/security-stop.md` immediately.

## Validate

Fire `on_resolve` (`sre/shared/hooks.md`) once recovery is confirmed:
- Verify both **System** and **Instance** status checks pass, native path analyzer reports `Reachable`, and application/SSH/RDP health probes return `200 OK` / clean login.

## Output

- **Owners:** [`cloud/templates/owner-explanation.md`](../../templates/owner-explanation.md) (+ [`cloud/templates/support-request.md`](../../templates/support-request.md) at stop points and [`sre/templates/owner-customer-notice.md`](../../../sre/templates/owner-customer-notice.md) if customers were affected).
- **L1 / L2 engineer:** [`cloud/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/escalation.md`](../../../sre/templates/escalation.md) and [`sre/templates/status-update.md`](../../../sre/templates/status-update.md) for P1/P2).
- **L3 platform admin:** [`cloud/templates/engineer-notes.md`](../../templates/engineer-notes.md) (+ [`sre/templates/rca.md`](../../../sre/templates/rca.md) for P1–P2 incidents).
