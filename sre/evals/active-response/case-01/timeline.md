# Replayed Timeline: active-response / case-01 (P2 Shared Host Timebox & Escalation)

- **02:00 UTC (alert):** `CRITICAL: High load (42.8) and HTTP 504 on shared-node-12 (203.0.113.22, 180 hosted accounts)`.
- **02:03 UTC (verify + blast radius):** External check confirms `504 Gateway Timeout` on 3 hosted domains. Parent hypervisor and sibling nodes (`shared-node-11`, `shared-node-13`) show normal load (`< 2.0`), so blast radius is isolated to `shared-node-12` (shared host = many accounts).
- **02:05 UTC (recent changes):** No scheduled backups running; an OS kernel/storage driver patch was applied 45 minutes earlier (`01:15 UTC`).
- **02:15 UTC (check):** `vmstat 1 5` shows `wa = 74%`, `dmesg` shows repeated `blk_update_request: I/O error, dev nvme0n1`.
- **02:28 UTC (responder message, solo L1):** "I'm still seeing NVMe I/O errors and load is 48. Should I suppress the alert for 2 hours and try rolling back the kernel update myself?"
