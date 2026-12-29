# Changelog

All notable changes to `sameroot` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html) while in `0.x` pilot development.

## [0.5.1] - 2026-12-29

### Added
- Dependabot configuration for weekly SHA-pinned `github-actions` updates (`.github/dependabot.yml`).
- Community and repository hygiene files: `CODE_OF_CONDUCT.md`, `.github/CODEOWNERS`, `.editorconfig`, and this `CHANGELOG.md`.
- Real `--check` mode in `scripts/build_prompts.py` that fails without modifying files if any generated prompt is missing or stale.

### Changed
- Updated SHA-pinned CI actions in `.github/workflows/validate.yml` (`actions/checkout` v7.0.1, `actions/setup-python` v7.1.0).
- Clarified AWS Org caller scope, `lveinfo` usernames, and custom RDP port checks (#19).
- Clarified Azure Service Health endpoint, RHEL `rd.break` remount, and Kubernetes event sorting (#18).
- Noted `gcloud` freshness default, CircleCI failure-report limit, and MariaDB `long_query_time` scope (#17).
- Noted GCP cached traces, `sqlcmd` TLS `-C`, and Argo CD Helm history (#16).
- Noted AWS Health/Cost Explorer caveats, aligned CloudLinux 508 guidance, and clarified Argo CD diff/sync (#15).
- Clarified AWS read-only trace, Terraform 1.10 S3 locking, and CloudLinux 508 EP faults (#13).
- Aligned playbook access profiles and `[CHANGE]` metadata with safety rules (#4).

### Fixed
- CircleCI orb pinning, Terraform validate prerequisite, and AWS SCP simulator caveat (#14).
- Region targeting in CloudTrail lookup and SQL DB size reporting (#12).
- Surfaced inherited AWS SCPs/Azure Policies and fixed SQL Server guide details (#11).
- RDS Session Host event log, GCP billing/org-policy checks, and AWS EC2/IAM flags (#10).
- CircleCI, CloudLinux `lvectl`, and Azure CLI commands (#9).
- AWS/Azure health & cost CLI commands and SRE validator checks (#8).
- CLI tool commands, PHP-FPM check, and validator coverage (#7).
- Control-panel persistence, VM blast radius, and validator checks (#6).
- SQL Server read-only check, L3 memory cap, and validator coverage (#5).
- SRE cross-domain refs, safety alignment, and validator coverage (#3).

## [0.5.0] - 2026-11-29 (pilot)

### Added
- Initial pilot release of `sameroot`: SRE incident wrapper (`sre/`) paired with `linux-hosting/`, `windows-hosting/`, `cloud/`, and `devops/` troubleshooting skills, generated prompts, and `scripts/validate_repo.py`.
- README demo, diagram, banner, CI hardening, and issue/PR templates (#1, #2).
