# Microsoft SQL Server

Based on: SQL Server 2019 / 2022 (Express, Web, Standard on Windows Server)   Updated: 2026-11-28

## Identity

| Attribute | SQL Server Express | SQL Server Web / Standard |
| --- | --- | --- |
| **Windows service** | `MSSQL$SQLEXPRESS` (named instance) | `MSSQLSERVER` (default) or `MSSQL$<INSTANCE>` |
| **Process** | `sqlservr.exe` | `sqlservr.exe` |
| **Hard edition limits** | **10 GB max per database**, **~1.4 GB RAM** buffer pool cap, 4 cores | Full OS RAM (up to 128 GB Standard / 64 GB Web) |
| **Error log path** | `C:\Program Files\Microsoft SQL Server\MSSQL*.SQLEXPRESS\MSSQL\Log\ERRORLOG` | `C:\Program Files\Microsoft SQL Server\MSSQL*.MSSQLSERVER\MSSQL\Log\ERRORLOG` |

## Health checks

| Check | Command (read-only) | Expected normal output |
| --- | --- | --- |
| **Service & RAM usage** | `Get-Service MSSQL*; Get-Process sqlservr -ErrorAction SilentlyContinue \| Select Name, @{N='RAM_MB';E={[math]::Round($_.WorkingSet64/1MB,1)}}` | `Running`; RAM comfortably below host ceiling (not starving OS/IIS) |
| **Configured `max server memory`** | `sqlcmd -E -Q "SELECT name, value_in_use FROM sys.configurations WHERE name = 'max server memory (MB)';"` *(add `-S .\<INSTANCE>`, e.g. `-S .\SQLEXPRESS`, for named instances; add `-C` if ODBC Driver 18+ or `go-sqlcmd` rejects a default local self-signed cert)* | Explicitly capped (e.g., 50–70% of host RAM on shared IIS+SQL box)—**not** `2147483647` |
| **Database size & recovery model** | `sqlcmd -E -Q "SELECT d.name, d.recovery_model_desc, d.state_desc, CAST(SUM(CASE WHEN mf.type = 0 THEN mf.size ELSE 0 END) * 8.0 / 1024 AS DECIMAL(10,1)) AS data_mb, CAST(SUM(CASE WHEN mf.type = 1 THEN mf.size ELSE 0 END) * 8.0 / 1024 AS DECIMAL(10,1)) AS log_mb FROM sys.databases d JOIN sys.master_files mf ON d.database_id = mf.database_id GROUP BY d.name, d.recovery_model_desc, d.state_desc;"` | `ONLINE`; Express `data_mb` well below `10240` MB (10 GB); `FULL` recovery DBs have active log backups |
| **Transaction log (`.ldf`) pressure** | `sqlcmd -E -Q "DBCC SQLPERF(LOGSPACE);"` | Log sizes proportional to workload; not growing unbounded on `C:\` |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` & profile rules) |
| --- | --- | --- |
| Host RAM at 98%, IIS App Pools crashing / RDP sluggish | Default `max server memory (MB) = 2147483647` (unlimited) on Web/Standard edition | Cap `max server memory (MB)` online via `sp_configure` + `RECONFIGURE` (L3) |
| `C:\` drive fills up rapidly | Database in `FULL` recovery model with no transaction log backups, causing `.ldf` bloat | Take a transaction log backup (or switch to `SIMPLE` with owner approval) before shrinking log—**never delete `.ldf` on disk** (L3) |
| `Could not allocate space ... PRIMARY filegroup is full` | SQL Server Express hit its hard **10 GB per-database limit** | Archive/purge old data with app owner or upgrade edition (L3) |

## Pain points

- **Uncapped `max server memory` is the #1 Windows hosting look-alike trap:** On a combined IIS + SQL Server box, `sqlservr.exe` legitimately caches pages up to `2147483647 MB`, starving IIS (`w3wp.exe`) and triggering Rapid-Fail Protection (`503`).
- **Never delete or detach a `.ldf` transaction log file:** Even if it is 80 GB and `C:\` is at 0 bytes, deleting `.ldf` corrupts the database. Always fix via SQL log backup + controlled shrink.

## Version notes

- **SQL Server 2022:** Improved tempdb metadata contention handling; Express edition remains capped at 10 GB per database.

## References

- Microsoft SQL Server Memory Configuration: https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/server-memory-server-configuration-options
- Microsoft SQL Server Transaction Log Management: https://learn.microsoft.com/en-us/sql/relational-databases/logs/manage-the-size-of-the-transaction-log-file
