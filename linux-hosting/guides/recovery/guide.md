# Linux Recovery, Restore ACLs & In-Place Upgrades

Based on: RHEL / AlmaLinux / Rocky Linux 8 & 9, Ubuntu 22.04 / 24.04   Updated: 2026-11-29

## Identity

| Attribute | RHEL / AlmaLinux / Rocky 8 & 9 | Debian / Ubuntu 22.04 & 24.04 |
| --- | --- | --- |
| **Emergency root reset** | GRUB `rd.break` → `mount -o remount,rw /sysroot` → `chroot /sysroot` | GRUB `init=/bin/bash` → remount `/` `rw` |
| **SELinux relabel check** | `getenforce` → `touch /.autorelabel` if `Enforcing`/`Permissive` | Usually AppArmor (no `.autorelabel` needed) |
| **ACL tools** | `getfacl`, `setfacl` (`acl` package) | `getfacl`, `setfacl` (`acl` package) |
| **In-place major upgrade** | `leapp preupgrade` / `leapp upgrade` (`/var/log/leapp/leapp-report.txt`) | `do-release-upgrade` |
| **User-change auditing** | `auditd` (`/var/log/audit/audit.log`, watch `useradd`/`usermod`/`passwd`) | `auditd` (`/var/log/audit/audit.log`) |

## Health checks

| Check | Command (read-only) | Expected normal output |
| --- | --- | --- |
| **SELinux mode** | `getenforce 2>/dev/null \|\| echo Disabled` | `Enforcing`, `Permissive`, or `Disabled` (decides whether `/.autorelabel` is needed after root reset) |
| **Inspect restored ACLs** | `getfacl <path>` | Ownership, mode, and extended ACLs match the live source server |
| **Leapp pre-upgrade blockers** | `grep -E 'Risk Factor: high\|inhibitor' /var/log/leapp/leapp-report.txt 2>/dev/null` | Empty before running `leapp upgrade` |
| **Recent user-management audit** | `ausearch -m ADD_USER,DEL_USER,USER_CHAUTHTOK -ts recent 2>/dev/null \| tail -n 20` | Only authorized admin activity (unexpected accounts trigger `sre/shared/security-stop.md`) |

## Common failures

| Symptom | Cause | Fix (requires owner/L3 approval & `[CHANGE]` tag) |
| --- | --- | --- |
| Root login still fails right after single-user `passwd root` on RHEL-family | Forgot `touch /.autorelabel` while SELinux was `Enforcing` (shadow file context broke) | Boot `rd.break` again, run `mount -o remount,rw /sysroot`, `chroot /sysroot`, `touch /.autorelabel`, and reboot (L3) |
| Restored LVM data lands in nested `<vg>-<lv>/` folder or `mv *` fails with `Argument list too long` | Backup agent (e.g., Veeam) preserves LVM volume group name as a subfolder during file-level restore | Flatten safely with `find <src>/ -mindepth 1 -maxdepth 1 -exec mv -n -t <dst>/ {} +` then `rmdir <src>` (L2/L3) |
| Permissions/ACLs broken after restore even with "preserve permissions" enabled | Target VM missing matching UIDs/GIDs or extended ACLs stripped during restore | Verify users/groups exist, export from source with `getfacl -R . > perms.acl`, and apply via `setfacl --restore=perms.acl` (L3) |
| `leapp upgrade` inhibited on CentOS 7 / RHEL 7 → 8 | Legacy kernel module (e.g., `pata_acpi`) loaded or cloned test VM lacks console/IP access | Review `/var/log/leapp/leapp-report.txt`, unload/remove inhibitor (`modprobe -r pata_acpi`), and test on a networked clone first (L3) |

## Pain points

- **Always verify owner approval before resetting `root`:** Password resets require verified owner authorization (`linux-hosting/shared/safety.md`).
- **Skip `touch /.autorelabel` only when SELinux is `Disabled`:** Running an unnecessary relabel on large filesystems adds downtime; skipping it when `Enforcing` locks out `root`.
- **Clone-test in-place upgrades first:** Never run `leapp upgrade` directly on production without validating on a cloned VM that has working console and network access.

## Version notes

- **RHEL / AlmaLinux / Rocky 9:** `rd.break` still works for single-user recovery, though `init=/bin/sh` or rescue media may be needed when GRUB password protection or full-disk encryption is enabled.

## References

- Red Hat Enterprise Linux Root Password Reset (GRUB `rd.break` & SELinux): https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/configuring_basic_system_settings/changing-and-resetting-the-root-password-from-the-command-line_configuring-basic-system-settings
- Red Hat Leapp In-Place Upgrade Documentation: https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/upgrading_from_rhel_7_to_rhel_8/index
