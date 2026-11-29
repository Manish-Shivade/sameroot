# sameroot

**Same root cause, same evidence, whoever asks.**

An open library of AI troubleshooting skills. A server owner on shared hosting and a senior engineer with root get the **same diagnosis from the same evidence**. Only the voice, the depth of the fix and the stop points change.

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg) ![Status: v0.5 pilot](https://img.shields.io/badge/status-v0.5%20pilot-orange.svg)

## Why this exists

When something breaks in production, the answer depends on who you ask. A site owner gets a vague support reply, a junior engineer gets a checklist, and only a senior engineer gets to the root cause. Generic chatbots guess, and most skill libraries teach AI how to *build* things, not how to *fix* them.

`sameroot` turns any capable AI agent into a careful troubleshooting partner. It starts from the **symptom** (an alert, a ticket or a red build), reads the **real evidence**, explains it in plain words, and proposes the **safest fix**. Anything that changes a system waits for a person.

## What makes it different

- **Symptom first.** Playbooks start where people really start: "site is slow", "can't RDP", "build is red", not a textbook chapter.
- **One diagnosis for everyone.** Say *"Explain that"* at any point and the session switches to owner voice without changing the diagnosis.
- **Safe by design.** Read-only by default. Every command that changes a system is tagged `[CHANGE]` and must state a **minimum access profile** and an **undo**. Each platform has its own never-run list.
- **Evidence, not guesses.** Works with the official MCP servers and CLIs of the platforms it covers, so the agent reads real logs and state instead of guessing from screenshots.
- **Hardened for the AI era.** A security stop-block halts normal troubleshooting on suspected compromise, a leaked secret, or prompt injection through CI.
- **Tested, not just written.** Every playbook ships with sanitized eval cases, including messy ones where a non-technical owner pastes a screenshot and asks "what broke?".
- **Generic and global.** No company, hostname, internal tool or customer detail anywhere in the repo.

## What's inside (v0.5)

| Pillar | Folder | Playbooks | Service guides |
|---|---|---|---|
| SRE incident wrapper | `sre/` | intake and triage, active response, "is it me or my host?" | n/a |
| Linux hosting | `linux-hosting/` | site slow, high load, server decommission | Apache, PHP-FPM, MariaDB, CloudLinux, recovery |
| Windows hosting | `windows-hosting/` | can't RDP, server slow | IIS, SQL Server, RDS, Hyper-V, performance |
| Cloud | `cloud/` | access denied, cost spike, VM unreachable | AWS, Azure, GCP |
| DevOps | `devops/` | red build triage, Terraform plan review, Argo CD out of sync | CI, Terraform/OpenTofu, Kubernetes/Helm |

The SRE layer owns the incident timeline, escalation, status updates, customer notices and RCA templates. Each domain plugs in through four hooks: `on_alert`, `on_check`, `on_stop_point` and `on_resolve`.

CI/CD coverage: CircleCI, Jenkins, GitHub Actions, GitLab CI. GitOps: Argo CD and Flux.

## Quick start

**Claude Code, Codex or any Agent Skills tool.** Clone the repo and open it. The root [`SKILL.md`](./SKILL.md) and [`AGENTS.md`](./AGENTS.md) route the request to the right pillar.

```bash
git clone https://github.com/Manish-Shivade/sameroot.git
cd sameroot
```

**ChatGPT, Gemini or any web chat.** Paste a ready-made prompt from a `prompts/` folder, for example:

- `linux-hosting/prompts/site-slow-owner.txt` for a site owner
- `linux-hosting/prompts/site-slow-engineer.txt` for an engineer
- `cloud/prompts/access-denied-aws.txt`, `devops/prompts/red-build-triage-engineer.txt`, `sre/prompts/owner-is-it-me.txt`

Then paste your symptom, error or log output.

## How a session works

1. **Intake.** The agent confirms what is broken, how bad it is and who is affected.
2. **Find your stack.** It identifies the panel, provider or CI system, and your access level (owner, L1, L2, L3).
3. **First look, read-only.** It gathers evidence with safe commands or MCP calls.
4. **Decision tree.** It rules out the look-alikes and names the root cause, with the evidence.
5. **Fix by profile.** It proposes the fix your access allows. Changes wait for a human.
6. **Validate and hand off.** It verifies the fix and produces notes, a customer-ready explanation, or a support request.

## Repository layout

```text
SKILL.md              Root router for all pillars
AGENTS.md             Entry point for coding and ops agents
sre/                  Incident workflow, shared rules, canonical templates, evals
linux-hosting/        Playbooks, service guides, shared safety rules, evals
windows-hosting/      Playbooks, service guides, shared safety rules, evals
cloud/                Playbooks, AWS/Azure/GCP guides, shared safety rules, evals
devops/               Playbooks, CI/Terraform/K8s guides, shared safety rules
docs/                 Design notes for the Windows, cloud and DevOps pillars
scripts/              build_prompts.py and validate_repo.py
.github/workflows/    CI validation on every push and pull request
```

## Safety model

- **Read-only until access is confirmed.** The default is to look, not touch.
- **Tagged changes.** `[CHANGE]` and `[BREAK-GLASS]` blocks always name a minimum profile and an undo.
- **Never-run lists** per platform, in each pillar's `shared/safety.md`.
- **Security stop-block.** Suspected compromise or a leaked secret ends normal troubleshooting and starts containment ([`sre/shared/security-stop.md`](./sre/shared/security-stop.md)).
- **No real data in the repo.** Examples use reserved documentation IPs and `example.com`. CI rejects anything else.

## Roadmap

`v0.5` is a pilot. Planned, not yet built:

- An automated find-and-fix flow: scanners feed one ranked list, the agent reproduces a bug, patches it, verifies, and opens a pull request for a person to merge.
- Open-source recipes for reviews teams usually pay for (account review, architecture review, security scanning, cost checks), with honest notes on what still needs a paid plan.
- More playbooks and eval cases per pillar.

## Validate locally

```bash
python3 scripts/build_prompts.py   # regenerate the copy-paste prompts
python3 scripts/validate_repo.py   # structure, safety tags, links, sanitization, prompt freshness
```

Never edit files in `*/prompts/` by hand. They are generated.

## Contributing

Playbooks, guides and eval cases are welcome. Read [`CONTRIBUTING.md`](./CONTRIBUTING.md) first. The short version: stay generic, respect the layer ownership, tag every change with a minimum profile and an undo, and ship sanitized evals.

## License

[MIT](./LICENSE)
