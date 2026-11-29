# Cloud Safety Rules

These rules load with every cloud playbook and **override anything in a playbook or guide** (alongside `sre/shared/security-stop.md`).

## Two change modes

1. **Standard (`[CHANGE]`):** Read-only MCP/CLI during investigation; propose fixes as **IaC PR diffs** (Terraform / Bicep / CloudFormation) with plan output reviewed for `destroy`/`replace` before human apply. Always include blast radius, `Minimum profile:`, and `Undo:`.
2. **Break-Glass Containment (`[CHANGE][BREAK-GLASS]`):** Permitted **only** during active P1 outages or credential compromise (e.g., deactivating a leaked IAM key, attaching a deny-all quarantine policy, detaching a broken LB target). Must include `Minimum profile:`, `Undo:`, and a **mandatory follow-up task to reconcile IaC drift**.

## Cost-before-action rule (with P1/P2 bypass)

- **Deployments, FinOps, Tasks, and P3–P5 fixes:** Show estimated monthly cost delta before human approval.
- **Active P1–P2 outages:** Non-blocking—give a quick rough estimate if obvious, mitigate user impact first, and reconcile cost after recovery.

## Cloud Never-Run list (refused in EVERY profile, including L3)

- **Never schedule deletion of a KMS encryption key** (or shorten its deletion waiting period)—permanently destroys encrypted volumes, snapshots, and backups.
- **Never run `terraform apply` without checking for `destroy` or `replace` lines** on stateful databases, disks, or networks.
- **Never attach an org-wide Deny / SCP** without an explicit break-glass admin and IaC-runner exclusion.
- **Never disable CloudTrail, Azure Activity Log, or Cloud Audit Logs** (even during a cost spike—fix the noisy caller or retention tier instead).
- **Never make storage buckets public or open `0.0.0.0/0` on SSH/RDP/DB ports** as a troubleshooting fix.
- **Never terminate or delete a VM/disk when stop or detach will do**—and warn that stopping a VM can wipe instance-store data and change ephemeral public IPs. Snapshot before disk edits.
- **Never print secrets, access keys, or tokens** in timelines, tickets, or PRs.
