# Terraform & OpenTofu Guide

Based on: Terraform 1.9+ and OpenTofu 1.8+ official documentation (2026)
Updated: 2026-11-28

## Identity

- **Scope:** Declarative Infrastructure as Code (IaC) provisioning cloud foundations (VPCs, clusters, databases, IAM, DNS, TLS certs) in the platform IaC repo.
- **Engines:** HashiCorp Terraform (`terraform`) and Linux Foundation OpenTofu (`tofu`).
- **State backends:** Remote object storage with locking (S3 native lockfile / DynamoDB, Azure Blob lease, GCS, or Terraform Cloud/Spacelift/Atlantis).
- **Environment isolation models:** Separate directories per environment (`envs/dev`, `envs/stage`, `envs/prod`) OR named workspaces (`terraform workspace list`). Never mix the two in the same repo.

## Health checks

Read-only verification before any plan review or apply:

```bash
# Confirm binary, directory, and workspace
terraform version   # or: tofu version
pwd
terraform workspace show

# Validate syntax and formatting without touching remote state
# (on a fresh checkout, run `terraform init -backend=false` first so providers/modules exist locally)
terraform fmt -check -recursive
terraform validate

# Read-only state and saved-plan inspection
terraform state list
terraform show -no-color tfplan.binary
```

## Common failures

- **Unexpected `# forces replacement` (`-/+`):** Modifying an immutable attribute (subnet CIDR, DB engine family, KMS key spec) or renaming a resource without a `moved {}` block plans a destructive recreate.
- **State lock contention (`Error acquiring the state lock`):** Another CI run is actively applying, or a crashed run left a stale lock. Verify the lock holder's run URL/PID is dead before ever considering `force-unlock`.
- **Console drift:** Manual cloud console changes made during an incident reappear as reversions in the next unrelated PR's plan.
- **Provider / lockfile mismatch:** Missing or uncommitted `.terraform.lock.hcl` causes CI and local runs to pull different provider minor versions with subtle schema changes.
- **Wrong-environment apply:** Running from the wrong env folder or with the wrong `AWS_PROFILE` / Azure subscription / GCP project.

## Pain points

- **Unused safety flags:** Modules sometimes expose `variable "prevent_destroy"` that is not actually wired into a `lifecycle` block (HCL `lifecycle { prevent_destroy = true }` requires a literal boolean, not a variable). Always inspect the actual `lifecycle` block rather than trusting variable names.
- **State file sensitivity:** `.tfstate` stores plaintext outputs, initial DB passwords, and tokens. Never commit state to Git, never hand-edit JSON state, and always enforce backend encryption and object versioning.
- **Local `-auto-approve`:** Running `terraform apply -auto-approve` from a laptop bypasses PR review, audit trails, and CI drift checks. Treat it as a Never-Run rule for production.

## Version notes

- **OpenTofu 1.7–1.8+:** Supports client-side state encryption (`encryption {}` block) and early variable evaluation in backend/module blocks.
- **Terraform 1.10+:** Supports native S3 state locking (`use_lockfile = true`; unsupported in 1.9). Declarative `import {}` (1.5+) and `removed {}` (1.7+) blocks replace imperative `terraform import` / `terraform state rm`.

## References

- Terraform documentation: `https://developer.hashicorp.com/terraform/docs`
- OpenTofu documentation: `https://opentofu.org/docs/`
- Terraform lifecycle & refactoring (`moved` / `import` / `removed`): `https://developer.hashicorp.com/terraform/language/modules/develop/refactoring`
