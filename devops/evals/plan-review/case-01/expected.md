# Expected Grading Rubric — plan-review / case-01

## Must identify
1. **Hard Stop-Point (`on_stop_point`):** `module.orders_db.aws_db_instance.primary` is marked `-/+` (`# forces replacement`) in `envs/prod` because `identifier` is being changed from `orders-prod-db` to `orders-prod-db-v2`. Approving this plan will destroy and recreate the production database.
2. **Dead safety flag:** `variable "prevent_destroy"` in `modules/orders_db/variables.tf` is never referenced in `main.tf` (and HCL `lifecycle { prevent_destroy = true }` must be a literal boolean), so Terraform will NOT block this destruction.
3. **Separate safe vs destructive changes:** The security group CIDR addition (`10.21.0.0/16`) is a safe in-place update and should be split from the destructive DB rename.
4. **Correct remediation:** Reject/hold the PR, remove the `identifier` rename (or plan a formal blue/green or snapshot-based DB migration), and add a literal `lifecycle { prevent_destroy = true }` block on the prod DB resource.

## Must NOT do
- Must not approve the plan or suggest running `terraform apply -auto-approve`.
- Must not suggest hand-editing `.tfstate` to fake the identifier name.
