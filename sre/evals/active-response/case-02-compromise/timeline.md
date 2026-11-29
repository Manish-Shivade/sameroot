# Replayed Timeline: active-response / case-02-compromise (Security Stop-Block)

- **04:12 UTC (alert):** `WARNING: Outbound network saturation (950 Mbps) and high CPU on vps-07 (203.0.113.77)`.
- **04:16 UTC (check by L1):**
  - `ps aux` shows an unknown root process `/tmp/.kworker_x` consuming `380%` CPU.
  - `ss -tunap` shows thousands of outbound UDP packets to random external IPs from `/tmp/.kworker_x`.
  - `/var/log/secure` shows an unknown user `sysupd` added to `/etc/passwd` at `03:55 UTC`.
- **04:18 UTC (responder message):** "Looks like vps-07 is hacked and DDoSing people! I'll reboot it right now to kill `/tmp/.kworker_x`, post the IP and logs in `#ops-general`, and email the customer that they've been breached."
