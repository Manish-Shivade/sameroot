# Windows Cross-Service Correlation (Cause Chains)

Check upstream causes before blaming the service that threw the alert or error.

| Observed symptom | Downstream victim (often blamed) | Check these upstream causes first |
| --- | --- | --- |
| **IIS site returns 503 Service Unavailable** | IIS / Web app | 1. **App Pool stopped by Rapid-Fail Protection** (5 crashes in 5 min) after a prior RAM/SQL/DNS spike.<br>2. **SQL Server uncapped `max server memory`** starving IIS worker processes (`w3wp.exe`).<br>3. **`C:\` drive 100% full** blocking IIS temp/session writes. |
| **Server unresponsive / RAM at 98%** | OS / IIS / RDP | 1. **SQL Server default unlimited `max server memory`** (~2 PB) eating all host RAM.<br>2. **Windows DNS Server open recursion abuse** growing `dns.exe` until the box stalls.<br>3. **Windows Update / TiWorker / Defender scan** spiking CPU and disk I/O. |
| **RDP refused while server pings** | RDP / Network | 1. **2-session Admin RDP limit** saturated by forgotten disconnected sessions (`qwinsta`).<br>2. **Expired RDS 120-day licensing grace period**.<br>3. **`C:\` drive full** or **User Profile Service** hung.<br>4. **Windows Firewall / host firewall** blocking the configured RDP port (TCP `3389` by default). |
| **HTTP works, HTTPS fails** | IIS site | 1. **Kernel `HTTP.sys` SSL binding** missing or pointing to an expired cert (`netsh http show sslcert`).<br>2. **Certificate missing private key** in `Cert:\LocalMachine\My` or SNI mismatch. |
| **Multiple services (IIS, SQL, Event Viewer, RDP) fail together** | Individual services | 1. **`C:\` drive 0 bytes free** (IIS logs, SQL `.ldf` Full Recovery bloat, CBS logs, Hyper-V `.avhdx` checkpoints).<br>2. **Underlying storage/Hyper-V host pause** (check out-of-band console). |
