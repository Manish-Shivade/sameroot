# Azure Provider Guide

Based on: Azure Management Groups, Entra ID / RBAC, Azure Policy, Virtual Machines, Network Watcher, Azure MCP Server 3.0   Updated: 2026-11-29

## Identity

| Layer | Azure Service / Construct |
| --- | --- |
| **Org hierarchy** | Tenant Root → Management Groups (keep to 3–4 levels) → Subscriptions → Resource Groups |
| **Org guardrails** | Azure Policy (assigned at Management Group or Subscription), Deny Assignments |
| **Audit & Provider Health** | Azure Activity Log, Azure Service Health & Resource Health |
| **Network path & console** | Azure Network Watcher (IP Flow Verify / Next Hop), Boot Diagnostics & Serial Console |
| **Cost & pricing** | Azure Cost Management, Anomaly Alerts, Azure MCP 3.0 Cost Optimization toolset |

## Health checks

| Check | Read-only CLI / MCP (`--read-only`) equivalent | Expected normal output |
| --- | --- | --- |
| **Provider health** | `az rest --method get --url "https://management.azure.com/subscriptions/<sub-id>/providers/Microsoft.ResourceHealth/availabilityStatuses?api-version=2024-02-01"` *(per-resource Resource Health only; query `.../providers/Microsoft.ResourceHealth/events?api-version=2025-05-01` for subscription-wide Service Health incidents and planned maintenance)* | Resources report `Available` (no active Resource Health / Service Health outage) |
| **Policy assignments** | `az policy assignment list --scope /subscriptions/<sub-id> --disable-scope-strict-match true` | Expected guardrails (including inherited Management Group policies); inspect `Deny` effect assignments |
| **Activity Log lookup** | `az monitor activity-log list --offset 6h --status Failed --max-events 20` | Exact `caller`, `operationName`, `statusMessage` (`AuthorizationFailed` / `RequestDisallowedByPolicy`) |
| **VM status & health** | `az vm get-instance-view --resource-group <rg> --name <vm> --query instanceView.statuses` | `PowerState/running` and `ProvisioningState/succeeded` |
| **Network path verify** | `az network watcher test-ip-flow --direction Inbound --protocol TCP --local <vm-ip>:<port> --remote <src-ip>:50000 --vm <vm> -g <rg>` | `Access: Allow` with matching NSG rule name |
| **Boot diagnostics** | `az vm boot-diagnostics get-boot-log --resource-group <rg> --name <vm>` | Clean boot log (no kernel panic / Windows Recovery loop) |
| **All-region cost check** | `az rest --method post --url "https://management.azure.com/subscriptions/<sub-id>/providers/Microsoft.CostManagement/query?api-version=2023-11-01" --body '{"type":"ActualCost","timeframe":"MonthToDate","dataset":{"granularity":"Daily","aggregation":{"totalCost":{"name":"PreTaxCost","function":"Sum"}},"grouping":[{"type":"Dimension","name":"ResourceLocation"},{"type":"Dimension","name":"ServiceName"}]}}'` | Spend concentrated only in approved regions and services |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` vs `[CHANGE][BREAK-GLASS]`) |
| --- | --- | --- |
| `RequestDisallowedByPolicy` despite Subscription Owner | Inherited Azure Policy at Management Group scope (e.g., allowed locations or required tags) | Verify compliance requirement; request scoped IaC policy exemption (L3) |
| VM unreachable after host degradation | Underlying Azure host fault | Verify temporary disk (`D:\`/`/mnt`) warning, then `az vm redeploy` (L2 Break-Glass on P1/P2) |
| Private endpoint resolves to public IP | Missing or mislinked Azure Private DNS Zone on hub/spoke VNet | Fix Private DNS Zone VNet link via IaC PR (L3) |

## Pain points

- **Hierarchy protection:** By default any Entra principal can create management groups until hierarchy protection is enabled—audit this in org reviews.
- **Deallocating a VM releases dynamic public IPs and wipes the temporary disk:** Always verify static IP allocation before `az vm deallocate` or `redeploy`.
- **PIM elevation expiry:** Platform admins using Privileged Identity Management frequently see sudden `AuthorizationFailed` when a JIT window expires mid-session.

## Version notes

- **Azure MCP Server 3.0 (stable Oct 2026):** Supports `--read-only` mode across Monitor, Resource Graph, and Cost Optimization; always run read-only during triage.

## References

- Azure MCP Server 3.0 Release: https://devblogs.microsoft.com/azure-sdk/azure-mcp-server-3-0-stable-release/
- Azure Service Health Overview: https://learn.microsoft.com/en-us/azure/service-health/overview
- Azure Boot Diagnostics: https://learn.microsoft.com/troubleshoot/azure/virtual-machines/boot-diagnostics
