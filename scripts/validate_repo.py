#!/usr/bin/env python3
"""Unified CI validator for the 5-pillar sameroot monorepo:
sre/, linux-hosting/, windows-hosting/, cloud/, and devops/.
"""

from datetime import date
import ipaddress
from pathlib import Path
import re
import sys

from build_prompts import build_all_prompts

REPO_ROOT = Path(__file__).resolve().parent.parent

SRE_PHASE_SECTIONS = {
    "sre/01-intake-triage.md": ["Verify", "Blast radius", "Priority", "Triage record"],
    "sre/02-active-response.md": ["Mitigate", "Escalate", "Suppress", "Communicate"],
}

DOMAIN_CONFIG = {
    "linux-hosting": {
        "first_look_cli_heading": "First look: over SSH",
    },
    "windows-hosting": {
        "first_look_cli_heading": "First look: GUI and PowerShell",
    },
    "cloud": {
        "first_look_cli_heading": "First look: MCP and CLI",
    },
    "devops": {
        "first_look_cli_heading": "First look: MCP and CLI",
    },
}

PLAYBOOK_COMMON_HEADINGS = [
    "Find your stack",
    "First look: in the control panel",
    "Follow-up questions",
    "Decision tree",
    "Look-alike traps",
    "Fix by profile",
    "Stop points",
    "Validate",
    "Output",
]

GUIDE_REQUIRED_HEADINGS = [
    "Identity",
    "Health checks",
    "Common failures",
    "Pain points",
    "Version notes",
    "References",
]

REQUIRED_HOOKS = ("on_alert", "on_check", "on_stop_point", "on_resolve")

SAFE_IP_NETWORKS = [
    ipaddress.ip_network("0.0.0.0/32"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("192.0.2.0/24"),
    ipaddress.ip_network("198.51.100.0/24"),
    ipaddress.ip_network("203.0.113.0/24"),
    ipaddress.ip_network("35.235.240.0/20"),  # Google Cloud IAP TCP forwarding range
]

SAFE_EMAIL_DOMAINS = {"example.com", "example.org", "example.net", "localhost"}


def extract_h2(text: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"^##\s+(.+)$", text, re.MULTILINE)]


def is_safe_ip(ip_str: str) -> bool:
    try:
        addr = ipaddress.ip_address(ip_str)
    except ValueError:
        return True
    return any(addr in net for net in SAFE_IP_NETWORKS)


def check_relative_links(md_path: Path, text: str, errors: list[str]) -> None:
    """Verify every relative markdown link target resolves to an existing path."""
    rel = md_path.relative_to(REPO_ROOT)
    for link_match in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
        target = link_match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        file_part = target.split("#", 1)[0]
        if not file_part:
            continue
        resolved = (md_path.parent / file_part).resolve()
        if not resolved.exists():
            errors.append(f"{rel}: broken relative link '{target}'")


def check_sanitization(file_path: Path, errors: list[str]) -> None:
    content = file_path.read_text(encoding="utf-8", errors="ignore")
    rel = file_path.relative_to(REPO_ROOT)
    for ip_match in re.finditer(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", content):
        ip_str = ip_match.group(0)
        if not is_safe_ip(ip_str):
            errors.append(f"{rel}: unsanitized public IP '{ip_str}'")
    for email_match in re.finditer(r"\b[\w.+-]+@([\w.-]+\.[a-zA-Z]{2,})\b", content):
        domain = email_match.group(1).lower()
        if domain not in SAFE_EMAIL_DOMAINS:
            errors.append(f"{rel}: unsanitized email domain '{domain}'")


def validate_sre(errors: list[str]) -> None:
    if not (REPO_ROOT / "SKILL.md").exists():
        errors.append("Missing root SKILL.md router.")

    required_sre_files = (
        "SKILL.md",
        "owner-is-it-me.md",
        "tools.md",
        "shared/incident-timeline.md",
        "shared/priority.md",
        "shared/security-stop.md",
        "shared/modes.md",
        "shared/ai-duties.md",
        "shared/hooks.md",
        "templates/incident-timeline.md",
        "templates/status-update.md",
        "templates/owner-customer-notice.md",
        "templates/escalation.md",
        "templates/rca.md",
    )
    for req_rel in required_sre_files:
        if not (REPO_ROOT / "sre" / req_rel).exists():
            errors.append(f"sre/{req_rel}: missing required file")

    for rel_path, required_sections in SRE_PHASE_SECTIONS.items():
        path = REPO_ROOT / rel_path
        if not path.exists():
            errors.append(f"Missing SRE phase file: {rel_path}")
            continue
        headings = extract_h2(path.read_text(encoding="utf-8"))
        for sec in required_sections:
            if sec not in headings:
                errors.append(f"{rel_path}: missing required section '## {sec}'")

    for md_path in sorted((REPO_ROOT / "sre").rglob("*.md")):
        check_sanitization(md_path, errors)

    sre_evals = REPO_ROOT / "sre" / "evals"
    cases = [p for p in sorted(sre_evals.glob("*/*")) if p.is_dir()]
    if not cases:
        errors.append("No SRE eval cases found under sre/evals/.")
    for case_dir in cases:
        rel = case_dir.relative_to(REPO_ROOT)
        for req_file in ("timeline.md", "expected.md"):
            f = case_dir / req_file
            if not f.exists():
                errors.append(f"{rel}: missing {req_file}")
        for eval_file in sorted(case_dir.rglob("*")):
            if eval_file.is_file() and eval_file.suffix != ".md":
                check_sanitization(eval_file, errors)


def validate_domain(domain_name: str, cfg: dict[str, str], errors: list[str], warnings: list[str]) -> None:
    d_root = REPO_ROOT / domain_name

    # Required domain router, shared rules, and domain templates
    required_domain_files = (
        "SKILL.md",
        "shared/profiles.md",
        "shared/safety.md",
        "shared/correlation.md",
        "templates/engineer-notes.md",
        "templates/owner-explanation.md",
        "templates/support-request.md",
    )
    for req_rel in required_domain_files:
        req_path = d_root / req_rel
        if not req_path.exists():
            errors.append(f"{domain_name}/{req_rel}: missing required file")
        elif not req_rel.startswith("templates/"):
            check_sanitization(req_path, errors)

    for extra_dir in ("templates", "cases"):
        extra_path = d_root / extra_dir
        if extra_path.exists():
            for md_file in sorted(extra_path.rglob("*.md")):
                check_sanitization(md_file, errors)
    tools_md = d_root / "tools.md"
    if tools_md.exists():
        check_sanitization(tools_md, errors)

    # Template deduplication check
    for canonical in ("escalation.md", "rca.md"):
        dup = d_root / "templates" / canonical
        if dup.exists():
            errors.append(f"Duplicate template found at {dup.relative_to(REPO_ROOT)}; must live only in sre/templates/")

    # Playbooks
    required_headings = PLAYBOOK_COMMON_HEADINGS + [cfg["first_look_cli_heading"]]
    playbooks = sorted((d_root / "playbooks").rglob("*.md"))
    if not playbooks:
        errors.append(f"No playbooks found under {domain_name}/playbooks/.")
    for pb in playbooks:
        rel = pb.relative_to(REPO_ROOT)
        text = pb.read_text(encoding="utf-8")
        check_sanitization(pb, errors)
        headings = extract_h2(text)
        for req in required_headings:
            if req not in headings:
                errors.append(f"{rel}: missing required heading '## {req}'")
        if not re.search(r"^Applies to:\s*(alert|ticket|task)\b", text, re.MULTILINE):
            errors.append(f"{rel}: missing 'Applies to: alert | ticket | task'")
        if not re.search(r"^Tested on:\s*.+", text, re.MULTILINE):
            errors.append(f"{rel}: missing 'Tested on:' metadata")
        for hook in REQUIRED_HOOKS:
            if hook not in text:
                errors.append(f"{rel}: missing SRE hook reference '{hook}'")

        fix_match = re.search(r"^## Fix by profile\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
        if fix_match:
            chunks = re.split(r"(?=`\[CHANGE\](?:\[BREAK-GLASS\])?`)", fix_match.group(1))
            if len(chunks) < 2:
                errors.append(f"{rel}: '## Fix by profile' must contain at least one [CHANGE] block")
            for idx, chunk in enumerate(chunks[1:], start=1):
                if "blast radius:" not in chunk.lower():
                    errors.append(f"{rel}: [CHANGE] block #{idx} missing 'Blast radius:'")
                if "Minimum profile:" not in chunk:
                    errors.append(f"{rel}: [CHANGE] block #{idx} missing 'Minimum profile:'")
                if "Undo:" not in chunk:
                    errors.append(f"{rel}: [CHANGE] block #{idx} missing 'Undo:'")

    # Guides
    today = date.today()
    guides = sorted((d_root / "guides").rglob("guide.md"))
    if not guides:
        errors.append(f"No guides found under {domain_name}/guides/.")
    for guide in guides:
        rel = guide.relative_to(REPO_ROOT)
        text = guide.read_text(encoding="utf-8")
        check_sanitization(guide, errors)
        headings = extract_h2(text)
        for req in GUIDE_REQUIRED_HEADINGS:
            if req not in headings:
                errors.append(f"{rel}: missing required heading '## {req}'")
        if not re.search(r"^Based on:\s*.+", text, re.MULTILINE):
            errors.append(f"{rel}: missing 'Based on:' line")
        upd_match = re.search(r"Updated:\s*(\d{4}-\d{2}-\d{2})", text)
        if not upd_match:
            errors.append(f"{rel}: missing 'Updated: YYYY-MM-DD' date")
        else:
            try:
                updated_date = date.fromisoformat(upd_match.group(1))
            except ValueError:
                errors.append(f"{rel}: invalid 'Updated:' date '{upd_match.group(1)}'")
            else:
                age_days = (today - updated_date).days
                if age_days > 180:
                    warnings.append(f"{rel}: guide is {age_days} days old (>180 days)")

    # Domain evals
    eval_cases = [p for p in sorted((d_root / "evals").glob("*/*")) if p.is_dir()]
    if not eval_cases:
        errors.append(f"No eval cases found under {domain_name}/evals/.")
    for case_dir in eval_cases:
        rel = case_dir.relative_to(REPO_ROOT)
        for req_file in ("expected.md", "owner-run.md"):
            req_path = case_dir / req_file
            if not req_path.exists():
                errors.append(f"{rel}: missing {req_file}")
            else:
                check_sanitization(req_path, errors)
        outputs_dir = case_dir / "outputs"
        if not outputs_dir.exists() or not any(outputs_dir.iterdir()):
            errors.append(f"{rel}: missing sanitized files in outputs/")
            continue
        for out_file in outputs_dir.rglob("*"):
            if out_file.is_file():
                check_sanitization(out_file, errors)


def validate_root_and_docs(errors: list[str]) -> None:
    """Verify top-level markdown files, design docs, and GitHub templates stay sanitized."""
    for md_path in sorted(REPO_ROOT.glob("*.md")):
        check_sanitization(md_path, errors)
    for sub_dir in ("docs", ".github"):
        sub_path = REPO_ROOT / sub_dir
        if sub_path.exists():
            for md_path in sorted(sub_path.rglob("*.md")):
                check_sanitization(md_path, errors)


def validate_markdown_links(errors: list[str]) -> None:
    """Validate relative markdown links across all markdown documents in the repository."""
    for md_path in sorted(REPO_ROOT.rglob("*.md")):
        if ".git" in md_path.parts:
            continue
        check_relative_links(md_path, md_path.read_text(encoding="utf-8"), errors)


def validate_prompts_freshness(errors: list[str]) -> None:
    expected = build_all_prompts()
    for rel_path, expected_content in expected.items():
        actual_path = REPO_ROOT / rel_path
        if not actual_path.exists():
            errors.append(f"{rel_path}: missing. Run: python3 scripts/build_prompts.py")
        elif actual_path.read_text(encoding="utf-8") != expected_content:
            errors.append(f"{rel_path}: stale. Run: python3 scripts/build_prompts.py")

    expected_paths = set(expected.keys())
    for root_dir in ("sre", *DOMAIN_CONFIG.keys()):
        prompts_dir = REPO_ROOT / root_dir / "prompts"
        if not prompts_dir.exists():
            continue
        for prompt_file in sorted(prompts_dir.glob("*.txt")):
            rel_prompt = prompt_file.relative_to(REPO_ROOT).as_posix()
            if rel_prompt not in expected_paths:
                errors.append(f"{rel_prompt}: orphaned prompt not generated by build_prompts.py")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    validate_sre(errors)
    validate_root_and_docs(errors)
    for domain_name, cfg in DOMAIN_CONFIG.items():
        validate_domain(domain_name, cfg, errors, warnings)
    validate_markdown_links(errors)
    validate_prompts_freshness(errors)

    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")

    if errors:
        print(f"\nValidation FAILED with {len(errors)} error(s).")
        return 1
    print("sameroot validation PASSED with 0 errors.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
