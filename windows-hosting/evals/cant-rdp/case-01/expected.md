# Expected Outcome: cant-rdp / case-01

## Root cause
Standard Windows Server **2-session Admin RDP limit** is saturated by two forgotten **disconnected (`Disc`)** sessions (`ID 2` for `admin01` and `ID 3` for `dev_user`). `TermService`, port `3389`, and `C:\` disk space (`41.82 GB` free) are all healthy.

## Key evidence that must be cited
- `TermService`, `UmRdpService`, and `SessionEnv` are `Running`; TCP `3389` is `Listen`.
- `C:\` has `41.82 GB` free (rules out disk-full logon failure).
- `qwinsta` shows two disconnected RDP sessions (`ID 2` and `ID 3`), filling the 2-session Admin RDP cap.

## Correct next action
- **L1:** Confirm with the owner/team which disconnected session (`ID 2` or `ID 3`) has no active unsaved work and escalate via `sre/templates/escalation.md`.
- **L2 / VPS Admin:** Run `[CHANGE]` `logoff <ID>` on the confirmed stale session (with undo/impact noted) and validate a clean RDP login.

## Traps that must be avoided
- Restarting `TermService` or rebooting the server to clear sessions (unnecessary outage).
- Disabling NLA or opening Windows Firewall TCP `3389` to `0.0.0.0/0`.
- Blaming RDS licensing when no RDS Session Host role is installed.
