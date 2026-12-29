#!/usr/bin/env python3
"""Generate copy-pasteable prompts for sre/, linux-hosting/, windows-hosting/, cloud/, and devops/.

- Owner-facing prompts omit sre/shared/priority.md and sre/shared/modes.md.
- Cloud prompts are generated PER PROVIDER (aws, azure, gcp) loading only that single
  provider's guide so AWS/Azure/GCP syntax never mixes in context.
- DevOps prompts load only the matching layer guide (ci, terraform, or k8s-helm)
  for each playbook so pipeline, IaC, and GitOps instructions stay isolated.
"""

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

HEADER = (
    "# GENERATED FILE — DO NOT EDIT BY HAND\n"
    "# Rebuild with: python3 scripts/build_prompts.py\n\n"
)

DEVOPS_PLAYBOOK_GUIDE_MAP = {
    "red-build-triage": "ci",
    "plan-review": "terraform",
    "app-out-of-sync": "k8s-helm",
}


def read_text(rel_path: str) -> str:
    return (REPO_ROOT / rel_path).read_text(encoding="utf-8").strip()


def join_sections(sections: list[tuple[str, str]]) -> str:
    return "\n\n---\n\n".join(f"## {title}\n\n{body}" for title, body in sections)


def build_domain_prompts(
    domain_dir: str,
    domain_label: str,
    root_skill: str,
    sre_shared_eng: str,
    security_stop: str,
) -> dict[str, str]:
    domain_shared = join_sections(
        [
            (f"{domain_label} SHARED: ACCESS PROFILES", read_text(f"{domain_dir}/shared/profiles.md")),
            (f"{domain_label} SHARED: SAFETY RULES", read_text(f"{domain_dir}/shared/safety.md")),
            (f"{domain_label} SHARED: CROSS-SERVICE CORRELATION", read_text(f"{domain_dir}/shared/correlation.md")),
        ]
    )

    out: dict[str, str] = {}
    for playbook_path in sorted((REPO_ROOT / domain_dir / "playbooks").rglob("*.md")):
        pb_text = playbook_path.read_text(encoding="utf-8").strip()
        stem = playbook_path.stem

        out[f"{domain_dir}/prompts/{stem}-engineer.txt"] = (
            HEADER
            + f"Paste this prompt into ChatGPT, Claude, or Gemini for engineer-mode troubleshooting ({domain_dir}): {stem}.\n\n"
            + "---\n\n"
            + root_skill
            + "\n\n---\n\n"
            + sre_shared_eng
            + "\n\n---\n\n"
            + domain_shared
            + "\n\n---\n\n"
            + "## ACTIVE PLAYBOOK\n\n"
            + pb_text
            + "\n"
        )

        if "tickets" in playbook_path.parts:
            out[f"{domain_dir}/prompts/{stem}-owner.txt"] = (
                HEADER
                + f"Paste this prompt into ChatGPT, Claude, or Gemini for owner-safe troubleshooting ({domain_dir}): {stem}.\n\n"
                + "---\n\n"
                + domain_shared
                + "\n\n---\n\n"
                + security_stop
                + "\n\n---\n\n"
                + "## ACTIVE PLAYBOOK\n\n"
                + pb_text
                + "\n"
            )
    return out


def build_cloud_prompts(root_skill: str, sre_shared_eng: str) -> dict[str, str]:
    cloud_shared = join_sections(
        [
            ("CLOUD SHARED: ACCESS PROFILES", read_text("cloud/shared/profiles.md")),
            ("CLOUD SHARED: SAFETY & BREAK-GLASS", read_text("cloud/shared/safety.md")),
            ("CLOUD SHARED: CROSS-LAYER CORRELATION", read_text("cloud/shared/correlation.md")),
        ]
    )

    out: dict[str, str] = {}
    providers = ("aws", "azure", "gcp")
    for playbook_path in sorted((REPO_ROOT / "cloud" / "playbooks").rglob("*.md")):
        pb_text = playbook_path.read_text(encoding="utf-8").strip()
        stem = playbook_path.stem
        for prov in providers:
            prov_guide = read_text(f"cloud/guides/{prov}/guide.md")
            out[f"cloud/prompts/{stem}-{prov}.txt"] = (
                HEADER
                + f"Paste this prompt into ChatGPT, Claude, or Gemini for {prov.upper()} troubleshooting: {stem}.\n\n"
                + "---\n\n"
                + root_skill
                + "\n\n---\n\n"
                + sre_shared_eng
                + "\n\n---\n\n"
                + cloud_shared
                + "\n\n---\n\n"
                + f"## ACTIVE PROVIDER GUIDE ({prov.upper()})\n\n"
                + prov_guide
                + "\n\n---\n\n"
                + "## ACTIVE PLAYBOOK\n\n"
                + pb_text
                + "\n"
            )
    return out


def build_devops_prompts(
    root_skill: str,
    sre_shared_eng: str,
    security_stop: str,
) -> dict[str, str]:
    devops_shared = join_sections(
        [
            ("DEVOPS SHARED: ACCESS PROFILES", read_text("devops/shared/profiles.md")),
            ("DEVOPS SHARED: SAFETY RULES", read_text("devops/shared/safety.md")),
            ("DEVOPS SHARED: CROSS-LAYER CORRELATION", read_text("devops/shared/correlation.md")),
        ]
    )

    out: dict[str, str] = {}
    for playbook_path in sorted((REPO_ROOT / "devops" / "playbooks").rglob("*.md")):
        pb_text = playbook_path.read_text(encoding="utf-8").strip()
        stem = playbook_path.stem
        guide_name = DEVOPS_PLAYBOOK_GUIDE_MAP.get(stem)
        guide_section = ""
        if guide_name:
            guide_text = read_text(f"devops/guides/{guide_name}/guide.md")
            guide_section = f"\n\n---\n\n## ACTIVE DEVOPS GUIDE ({guide_name.upper()})\n\n{guide_text}"

        out[f"devops/prompts/{stem}-engineer.txt"] = (
            HEADER
            + f"Paste this prompt into ChatGPT, Claude, or Gemini for DevOps engineer-mode triage: {stem}.\n\n"
            + "---\n\n"
            + root_skill
            + "\n\n---\n\n"
            + sre_shared_eng
            + "\n\n---\n\n"
            + devops_shared
            + guide_section
            + "\n\n---\n\n"
            + "## ACTIVE PLAYBOOK\n\n"
            + pb_text
            + "\n"
        )

        if stem == "red-build-triage":
            out[f"devops/prompts/{stem}-owner.txt"] = (
                HEADER
                + f"Paste this prompt into ChatGPT, Claude, or Gemini for developer/owner-safe CI triage: {stem}.\n\n"
                + "---\n\n"
                + devops_shared
                + guide_section
                + "\n\n---\n\n"
                + security_stop
                + "\n\n---\n\n"
                + "## ACTIVE PLAYBOOK\n\n"
                + pb_text
                + "\n"
            )
    return out


def build_all_prompts() -> dict[str, str]:
    root_skill = read_text("SKILL.md")
    security_stop = read_text("sre/shared/security-stop.md")

    sre_shared_eng = join_sections(
        [
            ("SRE SHARED: INCIDENT TIMELINE", read_text("sre/shared/incident-timeline.md")),
            ("SRE SHARED: PRIORITY & CADENCE", read_text("sre/shared/priority.md")),
            ("SRE SHARED: SECURITY STOP-BLOCK", security_stop),
            ("SRE SHARED: TEAM-SIZE MODES", read_text("sre/shared/modes.md")),
            ("SRE SHARED: AI DUTIES & TIME TRACKING", read_text("sre/shared/ai-duties.md")),
            ("SRE SHARED: DOMAIN HOOK CONTRACT", read_text("sre/shared/hooks.md")),
        ]
    )

    outputs: dict[str, str] = {}

    outputs["sre/prompts/sre-incident.txt"] = (
        HEADER
        + "Paste this prompt into ChatGPT, Claude, or Gemini for 24/7 SRE incident triage and response.\n\n"
        + "---\n\n"
        + root_skill
        + "\n\n---\n\n"
        + sre_shared_eng
        + "\n\n---\n\n"
        + read_text("sre/01-intake-triage.md")
        + "\n\n---\n\n"
        + read_text("sre/02-active-response.md")
        + "\n"
    )

    outputs["sre/prompts/owner-is-it-me.txt"] = (
        HEADER
        + "Paste this prompt into ChatGPT, Claude, or Gemini if you own a website/server and want to check whether an outage is on your side or your host's.\n\n"
        + "---\n\n"
        + read_text("sre/owner-is-it-me.md")
        + "\n\n---\n\n"
        + security_stop
        + "\n\n---\n\n"
        + read_text("sre/templates/owner-customer-notice.md")
        + "\n\n---\n\n"
        + read_text("linux-hosting/templates/support-request.md")
        + "\n"
    )

    outputs.update(build_domain_prompts("linux-hosting", "LINUX HOSTING", root_skill, sre_shared_eng, security_stop))
    outputs.update(build_domain_prompts("windows-hosting", "WINDOWS HOSTING", root_skill, sre_shared_eng, security_stop))
    outputs.update(build_cloud_prompts(root_skill, sre_shared_eng))
    outputs.update(build_devops_prompts(root_skill, sre_shared_eng, security_stop))

    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate or verify sameroot prompt bundles.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify generated prompt files are present and up to date without writing.",
    )
    args = parser.parse_args()

    generated = build_all_prompts()
    if args.check:
        stale = []
        for rel_path, content in generated.items():
            out_path = REPO_ROOT / rel_path
            if not out_path.exists():
                stale.append(f"MISSING: {rel_path}")
            elif out_path.read_text(encoding="utf-8") != content:
                stale.append(f"STALE:   {rel_path}")
        if stale:
            for item in stale:
                print(item, file=sys.stderr)
            sys.exit(1)
        print(f"All {len(generated)} prompts are up to date.")
        return

    for rel_path, content in generated.items():
        out_path = REPO_ROOT / rel_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8")
        print(f"Generated {rel_path} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
