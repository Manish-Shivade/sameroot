<div align="center">

<img src="assets/banner.jpg" alt="sameroot: same root cause, same evidence, whoever asks. SRE, Linux, Windows, Cloud, DevOps." width="100%">

Open AI troubleshooting skills for **Linux, Windows, SRE, cloud and DevOps**.<br>
A site owner with a control panel and an L3 engineer with root get **the same diagnosis**. Only the voice and the depth of the fix change.

[![Validate](https://github.com/Manish-Shivade/sameroot/actions/workflows/validate.yml/badge.svg)](https://github.com/Manish-Shivade/sameroot/actions/workflows/validate.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Status: v0.5 pilot](https://img.shields.io/badge/status-v0.5%20pilot-orange.svg)
![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex%20%7C%20any%20chat-8A2BE2.svg)

**14 playbooks · 16 service guides · 11 eval cases · 22 copy-paste prompts · 5 pillars**

[See it work](#see-it-work) · [Quick start](#quick-start) · [Coverage](#coverage) · [Safety](#safety-model) · [Roadmap](#roadmap)

</div>

---

## See it work

One real-shaped case from [`linux-hosting/evals/site-slow/case-01`](./linux-hosting/evals/site-slow/case-01): a WordPress checkout takes 15 seconds. Same evidence, two people asking.

**The evidence**

```text
dynamic page   ttfb: 14.820s        static /robots.txt   ttfb: 0.045s
vmstat         us 12  wa 2  si/so 0  free 6.2G
php-fpm        server reached max_children setting (5)
processlist    412  48s  Sending data                  SELECT * FROM wp_custom_logs WHERE ...
               415  41s  Waiting for table level lock  UPDATE wp_custom_logs ...
               416  39s  Waiting for table level lock  INSERT INTO wp_custom_logs ...
               (3 more inserts waiting)
```

<table>
<tr>
<th width="50%">Owner asks: <i>"Checkout is spinning, I only have cPanel. What broke?"</i></th>
<th width="50%">Engineer asks: <i>"Site-slow alert, here's my output."</i></th>
</tr>
<tr>
<td valign="top">

Your server is healthy. Checkout is slow because the **logging plugin added yesterday** is jamming the database: every checkout writes to its log table, and one long cleanup query has locked that table, so checkouts wait in line. Your homepage is fine because it doesn't write there.

**Safe step you can take now**
`[CHANGE]` Rename the plugin folder to `plugin-name.disabled` in File Manager.
**Undo:** rename it back.

I've also written a **support request** asking your host to check the database lock. Don't ask them to "raise PHP limits": that won't fix it.

</td>
<td valign="top">

**Root cause:** MariaDB table-level lock on `wp_custom_logs`. Query `412` (48s unindexed `SELECT`) blocks 5 writes in `Waiting for table level lock`.

**Downstream symptom:** PHP-FPM `max_children (5)`. Workers are waiting on the DB, not short on capacity.

**Ruled out:** server saturation (`us 12`, `wa 2`, no swap, 6.2G free); web and network (static TTFB `0.045s`).

**Next:** `SHOW TABLE STATUS LIKE 'wp_custom_logs'` (read-only; likely MyISAM). L3: InnoDB migration plan as `[CHANGE]` with undo.

**Trap avoided:** raising `pm.max_children` first.

</td>
</tr>
</table>

> One diagnosis, two voices. Say **"Explain that"** at any point and the session switches to owner voice without changing the root cause.

---

## Why this exists

When production breaks, the quality of the answer depends on who you ask. Owners get vague support replies, juniors get checklists, and only seniors get to the root cause. Generic chatbots guess, and most AI skill libraries teach agents how to **build** things, not how to **fix** them.

`sameroot` encodes how experienced operators actually work:

| | Generic chatbot | Typical skill library | **sameroot** |
|---|---|---|---|
| Starts from | Your question | A tool or topic | **The symptom:** alert, ticket or red build |
| Evidence | Guesses from text | Varies | **Reads real logs and state** via CLI and official MCP servers |
| Root cause vs symptom | Often fixes the symptom | Rarely explicit | **Decision trees and look-alike traps** in every playbook |
| Owners and engineers | One voice | Engineer only | **Same diagnosis, two voices** |
| Changes | Pastes commands | Pastes commands | **Read-only first.** Every change tagged with minimum access and an undo |
| Proof | None | Rare | **Eval cases** with expected root cause and traps |

---

## How it works

```mermaid
flowchart TD
    A["Symptom: alert · ticket · red build"] --> R{"Root router"}
    R -->|"compromise · leaked secret · prompt injection"| S["Security stop: contain first"]
    R -->|production alert| I["SRE intake: verify · blast radius · priority"]
    R -->|"owner: is it me or my host?"| O["Owner path"]
    R -->|specific symptom| D
    I --> D["Domain playbook: Linux · Windows · Cloud · DevOps"]
    O --> D
    D --> E["First look: read-only evidence"]
    E --> T["Decision tree: rule out look-alikes"]
    T --> F["Fix by access profile: [CHANGE] + undo, waits for a human"]
    F --> V["Validate and hand off: notes · owner explanation · support request · RCA"]
```

Every domain plugs into the SRE layer through four hooks: `on_alert`, `on_check`, `on_stop_point` and `on_resolve`. The SRE layer owns the incident timeline, escalation, status updates, customer notices and RCA.

---

## Quick start

**Claude Code, Codex, Cursor or any Agent Skills tool**

```bash
git clone https://github.com/Manish-Shivade/sameroot.git
cd sameroot
# open your agent here, then describe the symptom or paste the output
```

The root [`SKILL.md`](./SKILL.md) and [`AGENTS.md`](./AGENTS.md) route the request to the right pillar.

**ChatGPT, Gemini or any web chat**

Copy one prompt file, paste it into the chat, then paste your symptom or logs:

| You are | Problem | Prompt |
|---|---|---|
| Site owner | Site is slow | [`linux-hosting/prompts/site-slow-owner.txt`](./linux-hosting/prompts/site-slow-owner.txt) |
| Engineer | Site is slow | [`linux-hosting/prompts/site-slow-engineer.txt`](./linux-hosting/prompts/site-slow-engineer.txt) |
| Owner | Is it me or my host? | [`sre/prompts/owner-is-it-me.txt`](./sre/prompts/owner-is-it-me.txt) |
| Windows owner | Can't RDP | [`windows-hosting/prompts/cant-rdp-owner.txt`](./windows-hosting/prompts/cant-rdp-owner.txt) |
| Cloud engineer | AWS access denied | [`cloud/prompts/access-denied-aws.txt`](./cloud/prompts/access-denied-aws.txt) |
| Developer | Build is red | [`devops/prompts/red-build-triage-owner.txt`](./devops/prompts/red-build-triage-owner.txt) |
| On-call | Production incident | [`sre/prompts/sre-incident.txt`](./sre/prompts/sre-incident.txt) |

---

## Coverage

| Pillar | Playbooks | Service guides | Evals |
|---|---|---|---|
| **SRE** [`sre/`](./sre) | Intake and triage · Active response · Is it me or my host? | n/a | 3 |
| **Linux hosting** [`linux-hosting/`](./linux-hosting) | Site slow · High load · Server decommission | Apache · PHP-FPM · MariaDB · CloudLinux · Recovery | 2 |
| **Windows hosting** [`windows-hosting/`](./windows-hosting) | Can't RDP · Server slow | IIS · SQL Server · RDS · Hyper-V · Performance | 2 |
| **Cloud** [`cloud/`](./cloud) | Access denied · Cost spike · VM unreachable | AWS · Azure · GCP | 2 |
| **DevOps** [`devops/`](./devops) | Red build triage · Terraform plan review · Argo CD out of sync | CI · Terraform/OpenTofu · Kubernetes/Helm | 2 |

Panels: cPanel, Plesk, DirectAdmin. CI: CircleCI, Jenkins, GitHub Actions, GitLab CI. GitOps: Argo CD, Flux.

Every playbook has the same shape: **find your stack → first look (panel and CLI) → follow-up questions → decision tree → look-alike traps → fix by profile → stop points → validate → output.**

---

## Safety model

| Rule | What it means |
|---|---|
| **Read-only first** | Nothing changes until evidence confirms the branch and access is known. |
| **Tagged changes** | Every `[CHANGE]` and `[BREAK-GLASS]` block states blast radius, minimum access profile and an exact undo. |
| **Access profiles** | Owner (shared), Owner (root), L1 read-only, L2 reversible fixes, L3 changes. |
| **Never-run lists** | Refused at every level, including L3. For example: `chmod -R 777` on web roots, disabling the firewall as a "fix", `curl … \| bash` on production, killing the database during a backup. |
| **Security stop** | Suspected compromise, a leaked secret or prompt injection through CI ends normal troubleshooting and starts containment. See [`sre/shared/security-stop.md`](./sre/shared/security-stop.md). |
| **No real data** | Only RFC 5737 IPs and `example.com`. CI rejects anything else. |

---

## Quality gates

Every push runs [`scripts/validate_repo.py`](./scripts/validate_repo.py) in CI. It checks:

- every playbook has all required sections and all four SRE hooks
- every `[CHANGE]` block has a minimum profile and an undo
- every service guide has a source and an `Updated:` date
- every eval case has outputs, an expected root cause and an owner run
- no real IPs or hostnames anywhere
- generated prompts match their sources

```bash
python3 scripts/build_prompts.py   # regenerate copy-paste prompts (never edit */prompts/ by hand)
python3 scripts/validate_repo.py   # run the same checks as CI
```

---

## Roadmap

`v0.5` is a working pilot. Next:

- [ ] **Find and fix:** scanners feed one ranked list; the agent reproduces, patches, verifies and opens a PR for a person to merge
- [ ] **Paid capability, open recipe:** account reviews, architecture reviews, security scanning and cost checks rebuilt from free provider features and open-source tools
- [ ] **Securing AI in CI:** playbooks for prompt injection into CI agents and exposed agent secrets
- [ ] More playbooks per pillar: disk full, mail queue, SSL, DNS, state lock, CrashLoopBackOff, quota hit
- [ ] 2–3 eval cases per playbook, plus an eval runner

Design notes for the next pillars are in [`docs/`](./docs).

---

## Contributing

Playbooks, service guides and eval cases are welcome. Read [`CONTRIBUTING.md`](./CONTRIBUTING.md). In short: stay generic, respect layer ownership, tag every change with a minimum profile and an undo, and ship sanitized evals.

If this saves you a 3 a.m. guess, a ⭐ helps others find it.

## License

[MIT](./LICENSE)
