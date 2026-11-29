# Hosting, Cloud, DevOps & SRE Skills (`v0.5` Complete 5-Pillar Pilot)

An open, tool-agnostic skills monorepo uniting **24/7 SRE incident operations** (`sre/`) with four domain troubleshooting layers: **Linux hosting** (`linux-hosting/`), **Windows hosting** (`windows-hosting/`), **Multi-Cloud** (`cloud/`), and **DevOps delivery** (`devops/`).

- **Same diagnosis, different voice:** Repo/site owners and L1–L3 engineers reach the same evidence-backed root cause; only the voice, permitted actions, and stop points change.
- **One incident wrapper, zero duplicate templates:** `sre/` owns `incident-timeline.md`, `escalation.md`, `status-update.md`, `owner-customer-notice.md`, and `rca.md`. Every domain plugs in via four hooks (`on_alert`, `on_check`, `on_stop_point`, `on_resolve`).
- **Generic & global only:** Zero company, project, internal repo, hostname, IP, or customer details anywhere in the repository.

## Quick start

- **Claude Code / Codex / Agent Skills tools:** Open this repo root—`SKILL.md` and `AGENTS.md` route automatically across all five pillars.
- **ChatGPT / Gemini / web chat:** Paste a generated prompt from `sre/prompts/`, `linux-hosting/prompts/`, `windows-hosting/prompts/`, `cloud/prompts/`, or `devops/prompts/`.

## Repository layout

```text
hosting-sre-skills/
  SKILL.md                     Root router (sre + linux-hosting + windows-hosting + cloud + devops)
  AGENTS.md                    Entry point for coding/ops agents
  docs/                        Revised Windows, Cloud, and DevOps design docs
  sre/                         Incident wrapper, phase workflows, canonical templates, evals
  linux-hosting/               Linux playbooks (site-slow, high-load, server-decommission), 5 guides, evals
  windows-hosting/             Windows playbooks (cant-rdp, server-slow), 5 guides, evals
  cloud/                       Cloud playbooks (access-denied, cost-spike, vm-unreachable), AWS/Azure/GCP guides, evals
  devops/                      DevOps playbooks (red-build-triage, plan-review, app-out-of-sync), CI/Terraform/K8s-Helm guides, evals
  scripts/                     build_prompts.py + validate_repo.py
  .github/workflows/           CI validation on push and PR
```

## Validate locally

```bash
python3 scripts/build_prompts.py
python3 scripts/validate_repo.py
```
