# Terraform / OpenTofu Plan Review

Applies to: task
Tested on: Terraform 1.9+, OpenTofu 1.8+, AWS/Azure/GCP providers (2026-11)

Review an infrastructure-as-code plan before approval or apply so destructive replacements, wrong-environment applies, and unguarded stateful changes never hit production.

> **SRE hooks:** Call `on_alert` if an urgent infrastructure change is tied to an active incident. Call `on_check` after verifying workspace/environment folder, backend state, and plan diff. Call `on_stop_point` on any unexpected destroy/replacement of stateful resources, state corruption, or wrong-environment targeting. Call `on_resolve` after a clean apply and post-apply verification.

## Find your stack

Verify five facts before reading the plan diff:
1. **Engine & version:** Terraform vs OpenTofu, exact binary version, and `.terraform.lock.hcl` provider versions (see [Terraform Guide](../../guides/terraform/guide.md)).
2. **Environment isolation model:** Separate directories per environment (`envs/dev`, `envs/prod`) vs Terraform workspaces (`terraform workspace show`).
3. **Target account/project/subscription:** Confirm the authenticated cloud identity matches the intended environment.
4. **Execution runner:** Automated CI/PR runner (Atlantis, Spacelift, Terraform Cloud, GitHub Actions) vs local workstation.
5. **State backend & locking:** S3+DynamoDB/lockfile, Azure Blob lease, GCS, or remote state backend.

## First look: in the control panel

Read-only checks in the PR / IaC platform UI:
1. Read the plan summary line: `Plan: X to add, Y to change, Z to destroy`.
2. Scan every resource block for `# forces replacement`, `-/+`, or `- destroy`.
3. Check the PR diff against the plan: do the planned changes match only what the PR intended, or is unrelated manual drift mixed in?
4. Check which environment folder/stack triggered the plan (confirm `dev` changes are not accidentally queued against `prod`).
5. Check whether any stateful resources (DB, storage bucket, KMS key, VPC, cluster) are touched.

## First look: MCP and CLI

Run strictly read-only inspection commands (or read-only Terraform/cloud MCP tools):

```bash
# Confirm directory, workspace, and active cloud identity BEFORE reading/running plan
pwd
terraform workspace show
# Verify active cloud identity matches target env (aws sts get-caller-identity / az account show / gcloud config list)

# Inspect saved plan file in JSON without mutating anything
terraform show -no-color tfplan.binary
terraform show -json tfplan.binary | jq '(.resource_changes // [])[] | select(.change.actions | index("delete")) | {address, actions: .change.actions}'

# Verify safety flags are actually wired into lifecycle blocks (not dead variables)
grep -rn "prevent_destroy" .
```

Check for **dead safety flags**: confirm that any `prevent_destroy` or `deletion_protection` variable is actually referenced inside a `lifecycle` or resource argument rather than sitting unused in `variables.tf`.

## Follow-up questions

- Was a manual hotfix made in the cloud console since the last apply (explaining unexpected drift in the plan)?
- If a replacement (`-/+`) is intentional, is there a tested backup/snapshot and maintenance window?
- Does this change alter IAM trust policies, security groups, or ingress rules that require security review?

## Decision tree

1. **Active directory, workspace, or cloud account does NOT match the intended environment?**
   - **STOP** (`on_stop_point`). Do not approve or run apply. Fix the folder/profile/runner target first.
2. **Plan shows `- destroy` or `-/+` (`# forces replacement`) on stateful resources (DB, disk, bucket, KMS, cluster, DNS zone)?**
   - **STOP** (`on_stop_point`). Never approve blindly. Determine why replacement is forced (immutable attribute change, provider upgrade, renamed resource address without a `moved {}` block).
3. **Plan shows unexpected drift unrelated to the PR?**
   - Pause and reconcile who changed the live resource (`cloud/` audit logs). Decide whether to import/codify the change in IaC or revert the console edit before applying the PR.
4. **Plan fails with state lock error (`Error acquiring the state lock`)?**
   - Verify no active CI run or teammate is currently running `apply`. Never run `force-unlock` until the lock owner and PID/run URL are confirmed dead.
5. **Plan is additive or safe in-place updates only (`0 to destroy`) and matches the PR diff?**
   - Proceed through standard PR approval and CI apply.

## Look-alike traps

- **Wrong-environment folder or profile:** In separate-folder layouts (no workspaces), running `plan`/`apply` in `prod/` with `dev` variables—or with the wrong `AWS_PROFILE` / `az account`—silently targets the wrong estate. Always verify `pwd` + caller identity.
- **Renamed module/resource without `moved {}` block:** Refactoring a resource name causes Terraform to plan `destroy` + `create` instead of an in-place rename. Add a `moved {}` block so state migrates without downtime.
- **Unused `prevent_destroy` variable:** A module declares `variable "prevent_destroy" { default = true }` that is never wired into a `lifecycle` block (or cannot be dynamic in HCL), giving false confidence during review.
- **Hidden console drift bundled into a routine PR:** A small tag edit picks up an uncodified firewall or IAM change made during an earlier break-glass incident and silently reverts it on apply.
- **Sensitive values in plan output or `.tfvars` in git:** Passing plaintext secrets in `.tfvars` or printing them in unredacted outputs leaks credentials into CI logs and state files.
- **Stale saved plan:** Applying a `tfplan` generated hours earlier after another PR merged can overwrite newer state. Always regenerate the plan against latest `main`.

## Fix by profile

### Owner / Developer
- Add missing `moved {}` blocks for refactors, remove hardcoded secrets from `.tfvars`, and split unrelated drift fixes into a separate PR.

### L2 (IaC reviewer / DevOps engineer)
`[CHANGE]` **Draft a revert PR for an unsafe or broken IaC commit**
- Blast radius: Prepares a rollback PR in the IaC repository without mutating live cloud state until L3 approves and applies.
- Minimum profile: L2 DevOps engineer
- Action: When a recent merge introduced unintended drift or a broken non-stateful change, open a `git revert <SHA>` PR and verify the resulting plan shows zero unexpected destroys before L3 approval.
- Undo: Close the unmerged revert PR, or revert the revert commit once the underlying fix is ready.

### L3 (Apply, state lock & state surgery)
`[CHANGE]` **Approve and apply a verified non-destructive plan via CI**
- Blast radius: Modifies target environment cloud resources strictly matching the reviewed `0 to destroy` plan.
- Minimum profile: L3 senior / platform engineer
- Action: Confirm `0 to destroy`, verified target account/folder, and clean PR diff; merge PR so the CI runner executes `apply` on the saved plan.
- Undo: Open a revert PR (`git revert <SHA>`), review the resulting plan, and apply through CI.

`[CHANGE]` **Clear a confirmed stale state lock**
- Blast radius: Releases the backend state lock for that workspace/folder; unsafe if an apply is still running.
- Minimum profile: L3 senior / platform engineer (state backend write access after zero-writer check)
- Action: After verifying the lock's CI run/PID is dead and no apply is running, back up state if needed, run `terraform force-unlock <LOCK_ID>` (or clear via CI job), and re-run `plan`.
- Undo: No state mutation occurs; re-running `plan` re-acquires and releases a clean lock automatically.

`[CHANGE][BREAK-GLASS]` **Backup state and perform targeted state import or `moved` recovery**
- Blast radius: Rebinds state addresses in that workspace/folder without destroying live infrastructure when verified with a zero-diff plan.
- Minimum profile: L3 senior / platform engineer (with SRE `on_stop_point` and backup verified)
- Action: Take an immutable backup of remote state (`terraform state pull > backup.tfstate` stored in an encrypted, non-git location), add `import {}` / `moved {}` blocks in HCL, and verify a zero-diff `plan` before any apply.
- Undo: Restore the pre-change remote state version from backend object versioning if state indexing was corrupted.

## Stop points

Trigger `on_stop_point` and halt immediately if:
- Any stateful resource shows `# forces replacement` or `- destroy` without an approved migration and backup plan.
- Target cloud account/project/subscription does not match the PR's stated environment.
- An L1/L2 reviewer finishes validating a plan that requires `terraform apply`, `terraform force-unlock`, or state surgery (escalate to L3 via `sre/templates/escalation.md`).
- Someone asks to hand-edit `.tfstate`, run `terraform apply -auto-approve` locally against production, or force-unlock without verifying no apply is in flight.
- Secrets appear in `.tfvars`, plan stdout, or git diffs.

## Validate

1. Confirm CI `apply` completed cleanly with expected `Apply complete! Resources: X added, Y changed, Z destroyed`.
2. Run a follow-up read-only `terraform plan` (or drift check) and confirm `No changes. Your infrastructure matches the configuration`.
3. Verify affected services remain healthy in monitoring/cloud console and call `on_resolve`.

## Output

Use the matching template:
- Internal notes: [Engineer Notes](../../templates/engineer-notes.md)
- Developer/owner update: [Owner Explanation](../../templates/owner-explanation.md)
- Escalation or post-incident review: canonical `sre/templates/escalation.md` or `sre/templates/rca.md`
