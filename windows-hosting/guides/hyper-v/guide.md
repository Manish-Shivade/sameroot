# Hyper-V & Out-of-Band Recovery

Based on: Hyper-V on Windows Server 2019 / 2022 / 2025 (Standalone & SCVMM-Managed)   Updated: 2026-11-29

## Identity

| Attribute | Standalone Hyper-V Host | SCVMM-Managed Hyper-V Cluster |
| --- | --- | --- |
| **Management tools** | Hyper-V Manager (`virtmgmt.msc`), PowerShell `Hyper-V` module | SCVMM Console + host-level Hyper-V Manager fallback |
| **Default VM/VHDX paths** | `D:\Hyper-V\`, `D:\Virtual Hard Disks\` (host-specific) | Cluster Shared Volumes (`C:\ClusterStorage\Volume*\`) |
| **Local ISO fallback path** | Local host folder (e.g., `C:\ISO\`) | SCVMM Library (fall back to local `C:\ISO\` if Library is down) |
| **Isolated DR switch** | `New-VMSwitch -SwitchType Internal` + NAT | Isolated Internal/Private vSwitch for DR restore validation |

## Health checks

| Check | Command (read-only PowerShell on Hyper-V host) | Expected normal output |
| --- | --- | --- |
| **VM states & pauses** | `Get-VM \| Select-Object Name, State, Status, Uptime` | Production VMs `Running` (none `Paused-Critical` from full storage) |
| **Forgotten checkpoints (`.avhdx`)** | `Get-VM \| Get-VMSnapshot \| Select-Object VMName, Name, CreationTime` | No stale multi-week checkpoints growing on host volumes |
| **Host volume free space** | `Get-PSDrive -PSProvider FileSystem \| Where-Object {$_.Used -ne $null} \| Select Name, @{N='FreeGB';E={[math]::Round($_.Free/1GB,2)}}` | Adequate headroom (`> 15%`) so VMs do not pause in `Critical` state |
| **Virtual switches & NICs** | `Get-VMSwitch \| Select-Object Name, SwitchType, NetAdapterInterfaceDescription` | Expected External/Internal switches bound cleanly |

## Common failures

| Symptom | Cause | Fix (see playbook for `[CHANGE]` & profile rules) |
| --- | --- | --- |
| VM pauses in `Paused-Critical` state | Host disk filled by forgotten `.avhdx` checkpoints or unmonitored VHDX growth | Free space on host volume safely, then merge/remove obsolete checkpoints (L3) |
| Urgent VM build blocked because SCVMM Library is down | SCVMM cannot mount ISOs outside its Library server | Provision VM directly on the target Hyper-V host using a local ISO (`C:\ISO\`, Gen 2 firmware/DVD boot order), then **Refresh** the host in SCVMM and make HA (L3) |
| Restored DR test VM causes IP conflict on production network | Restored guest boots with its production static IP attached to the External vSwitch | Attach DR-restored VMs to a dedicated **Internal Hyper-V Switch** (`New-VMSwitch -SwitchType Internal`) with host NAT before powering on (L3) |
| Guest boots to UEFI shell or Recovery screen | Missing/corrupted boot entry, Secure Boot mismatch on Linux guest, or detached VHDX | Check VM Settings → Firmware boot order & Secure Boot template (L3) |

## Pain points

- **Maintain a local ISO cache on Hyper-V hosts:** Keeping current OS ISOs locally (e.g., `C:\ISO\`) prevents a central SCVMM Library outage from blocking emergency server builds.
- **Never power on a restored backup VM on the live External switch:** Always verify the network mapping points to an isolated Internal/DR switch first.
- **Use a 30-day powered-off cooling-off period for VM decommissions:** Verify the final backup, shut down gracefully, leave powered off for 30 days, and only then delete the VM + checkpoints, remove it from backup jobs, and confirm storage reclamation.

## Version notes

- **Windows Server 2022 / 2025 Hyper-V:** Generation 2 VMs default to UEFI + Secure Boot (`Microsoft Windows` template); Linux guests require switching the Secure Boot template to `Microsoft UEFI Certificate Authority` (or disabling Secure Boot if required by the distro).

## References

- Microsoft Hyper-V Troubleshooting Overview: https://learn.microsoft.com/en-us/troubleshoot/windows-server/virtualization/virtualization-overview
- Microsoft Hyper-V Virtual Switch & NAT Networking: https://learn.microsoft.com/en-us/virtualization/hyper-v-on-windows/user-guide/setup-nat-network
