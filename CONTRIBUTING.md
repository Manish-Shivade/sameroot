# Contributing

Keep the repository generic and global: no employer names, internal tools, private hostnames, ticket IDs, or customer data.

## Rules for every PR

1. **Respect layer ownership:**
   - Put incident workflow rules and shared templates (`incident-timeline.md`, `escalation.md`, `status-update.md`, `owner-customer-notice.md`, `rca.md`) in `sre/`. Never duplicate `escalation.md` or `rca.md` inside a domain repo.
   - Put symptom playbooks, service guides, and domain templates (`engineer-notes.md`, `owner-explanation.md`, `support-request.md`) in the domain folder (e.g., `linux-hosting/`).
2. **Implement the four SRE hooks:** Every domain playbook must reference `on_alert`, `on_check`, `on_stop_point`, and `on_resolve`.
3. **Follow exact templates & safety rules:**
   - Every `[CHANGE]` block must include `Minimum profile:` and `Undo:`.
   - Every service guide must include `Based on:` and `Updated: YYYY-MM-DD`.
   - Keep files under `shared/` concise (target under 40–50 lines) so always-loaded context stays sharp.
4. **Ship sanitized evals:**
   - Domain playbooks ship with 2–3 cases (`outputs/`, `expected.md`, `owner-run.md`).
   - SRE phases ship with replayed `timeline.md` + `expected.md` scoring process quality.
   - Use only RFC 5737 IPs (`192.0.2.x`, `198.51.100.x`, `203.0.113.x`) and `example.com`/`example.org`/`example.net`.
5. **Rebuild prompts and run CI checks before committing:**
   ```bash
   python3 scripts/build_prompts.py
   python3 scripts/validate_repo.py
   ```
