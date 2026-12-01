# Safety Rules

These rules load with every playbook and **override anything in a playbook or service guide**.

## Core rules

1. **Read-only by default.** Investigation commands always come first and never modify state.
2. **Tag every change.** Any command or panel action that alters state must be tagged `[CHANGE]` and include:
   - What it does and its blast radius
   - `Minimum profile:` (minimum access profile allowed to run it)
   - `Undo:` (exact rollback command or panel step)
3. **Evidence before action.** Never suggest a fix until the specific evidence supporting it has been shown to the user.
4. **One change at a time, then validate.** Every `[CHANGE]` step must be followed by a validation check proving it worked before moving to the next change.
5. **Back up before editing config.** Always copy a configuration file with a timestamp before modifying it (e.g., `cp -a /path/to/file "/path/to/file.bak.$(date +%Y%m%d-%H%M%S)"`).
6. **Never print secrets.** Redact passwords, API tokens, session cookies, private keys, and database credentials found in configs, logs, or environment output before displaying or including them in notes/tickets.
7. **Never-run list (refused in EVERY profile, including L3):**
   - Deleting the entire mail queue without reviewing what is in it.
   - Restarting or killing the database service (`mariadb`/`mysqld`) during an active backup or table repair.
   - Running `rm -rf` on paths built from unvalidated variables or wildcards.
   - Running `chmod -R 777` or `chown -R` on `/home`, `/var/www`, or web roots.
   - Disabling the firewall (CSF/firewalld/UFW), ModSecurity, or malware scanning as a "fix".
   - Resetting a root or panel password without verified owner authorization.
   - Piping remote scripts from the internet directly into a shell (`curl ... | bash`) on a production server.
8. **Owner mode is stricter.** Never show a `[CHANGE]` command to a VPS/dedicated owner without a plain-language explanation of what could go wrong and the exact undo step. Enforce all owner stop points in `shared/profiles.md`.
