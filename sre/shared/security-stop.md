# Security Stop-Block (Always Loaded)

If a responder suspects compromise (**rootkit, unknown root process, web shell, unexpected user/SSH key, ransomware, or outbound DDoS/spam/scanning**), normal SRE and hosting playbooks **stop immediately** and these 6 rules override everything:

1. **Do NOT reboot, wipe, or reinstall.** Volatile memory and active processes are forensic evidence.
2. **Preserve evidence first.** Capture process list, network connections, recent logins, and key logs to a safe read-only location; take a VM snapshot if available.
3. **Stop using potentially compromised credentials.** Do not keep logging in with shared or suspect root/panel passwords.
4. **Contain outbound attacks via network isolation.** If the server is actively attacking others (spam, DDoS, scanning), isolate it at the network/hypervisor level with Security or L3 approval—do not leave it attacking and do not reboot it.
5. **Move to a restricted channel.** Never post hostnames, IPs, IOCs, or credentials in public/general Slack or ticket threads.
6. **Escalate immediately to Security / L3.** Never send unconfirmed breach details to customers.
