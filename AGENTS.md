# AGENTS.md — Hosting, Cloud, DevOps & SRE Skills Monorepo

This repository pairs an **SRE incident wrapper** (`sre/`) with four domain repos: `linux-hosting/`, `windows-hosting/`, `cloud/`, and `devops/`.

## Entry point

1. Always start at the root [`SKILL.md`](./SKILL.md). Never let domain routers compete with `sre/SKILL.md`.
2. **Ownership boundary:**
   - `sre/` owns intake, verification, blast radius, priority, timeline, comms, escalation, handoff, security stop-block, and RCA (`sre/templates/` is the single source of truth for `escalation.md` and `rca.md`).
   - `linux-hosting/`, `windows-hosting/`, `cloud/`, and `devops/` own symptom decision trees, tool/service guides, domain safety rules, fixes, and validation via the four hooks (`on_alert`, `on_check`, `on_stop_point`, `on_resolve`).
3. **Context isolation:** Load only the active domain's shared rules and the single matching provider/tool guide needed for the current branch.
4. **Safety overrides everything:** Enforce `sre/shared/security-stop.md` plus the active domain's `shared/safety.md`.
5. **Do not edit `*/prompts/` by hand.** Regenerate and validate before committing:
   ```bash
   python3 scripts/build_prompts.py
   python3 scripts/validate_repo.py
   ```
