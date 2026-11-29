# DevOps Generic Action → MCP & CLI Tool Mapping

Run every MCP server in **read-only mode** during investigation (`MCP_READ_ONLY=true` on Argo CD, read-only toolsets on GitHub, read-only tokens on Terraform/CI). Re-runs, syncs, applies, and unlocks are `[CHANGE]` steps requiring human approval.

| Generic DevOps action | Official MCP server (read-only first) | CLI / Local fallback |
| --- | --- | --- |
| **Read failed CI step logs** | GitHub MCP, GitLab MCP (`get_pipeline`), CircleCI MCP (`get_job_logs`), Jenkins MCP (`getBuildLog`, `searchBuildLog`) | `gh run view --log-failed`, `circleci`, Jenkins console |
| **Check flaky test history** | Jenkins MCP (`getFlakyFailures`), CircleCI MCP (`list_job_tests`) | JUnit XML artifacts across last N runs |
| **Validate pipeline config** | CI MCP / repo read | `actionlint`, `circleci config validate`, Jenkins declarative-linter, GitLab CI Lint |
| **Inspect IaC plan & state** | Terraform MCP Server | `terraform plan` / `tofu plan`, `terraform show` |
| **Inspect GitOps diff & health** | `mcp-for-argocd` (`MCP_READ_ONLY=true`) | `argocd app diff`, `flux diff`, `kubectl describe` |
| **Scan code / IaC / pipelines / secrets** | Repo read + SARIF hub | `zizmor`, `gitleaks`, `Checkov`, `Trivy` (pinned by SHA/digest), `Opengrep`, `OSV-Scanner`, `Infracost` |
