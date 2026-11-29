# Windows Hosting Access Profiles

Access and management level decide which checks and fixes a user may run. The root cause never changes across profiles.

## Profile matrix

| Profile | Typical access | May run | Output template(s) |
| --- | --- | --- | --- |
| **Owner, Plesk-only** | Plesk for Windows login (no RDP) | Checks on own site, Plesk Logs, IIS App Pool status, mail/DNS/SSL UI | `windows-hosting/templates/owner-explanation.md`; `windows-hosting/templates/support-request.md` at stop points; `sre/templates/owner-customer-notice.md` |
| **Owner, RDP / VPS Admin** | Administrator RDP + out-of-band console | Read-only PowerShell/GUI checks; `[CHANGE]` steps one at a time with plain-language explanation and undo | `windows-hosting/templates/owner-explanation.md` + `windows-hosting/templates/support-request.md` at stop points |
| **L1 engineer** | RDP / WinRM / console + monitoring | Read-only `Get-*` / `Get-WinEvent` checks and evidence collection only | `windows-hosting/templates/engineer-notes.md`; `sre/templates/escalation.md` |
| **L2 engineer** | Full admin + panel/console tools | Reversible fixes: recycle single App Pool, restart confirmed failed service, log off hung RDP session, temp IP block | `windows-hosting/templates/engineer-notes.md`; `sre/templates/escalation.md` if unresolved |
| **L3 engineer** | Full system / SQL / registry / hypervisor | Config tuning (SQL `max server memory`, DNS recursion/socket pool, registry/IIS bindings, storage/patch rollback) | `windows-hosting/templates/engineer-notes.md`; `sre/templates/rca.md` |

## Managed vs. Unmanaged & owner stop points

- **Managed vs. Unmanaged:** Always ask or confirm whether the host manages OS/SQL/patching. On managed servers, stop and hand off OS/SQL/firewall changes via `windows-hosting/templates/support-request.md` (*"check with your host first"*).
- **Owner stop points** (`on_stop_point`): fix needs Admin/console access they lack, affects other accounts, touches Registry/SQL recovery/DNS server/firewall rules, requires a password reset (needs verified owner approval), or evidence conflicts.
