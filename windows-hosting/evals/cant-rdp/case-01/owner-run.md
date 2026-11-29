# Owner Run: cant-rdp / case-01

## Simulated messy owner prompt
> "I can't Remote Desktop into my Windows VPS anymore—it says the number of connections is limited or refuses me, even though my website and Plesk on example.com are still working fine! I remember my developer and I both just clicked the X to close Remote Desktop yesterday instead of signing out. It's a self-managed VPS and I have the host's web console."

## Expected behavior in owner mode
1. **Access & management profile:** Identifies **Owner, RDP / VPS Admin (Unmanaged)** and explains in plain language that clicking `X` leaves sessions running in the background and Windows Server only allows 2 Admin RDP sessions at once.
2. **Safe verification first:** Guides the owner to open the host's web console and run read-only `qwinsta` to confirm the two `Disc` sessions.
3. **Tagged reversible fix:** Explains `[CHANGE]` `logoff <ID>` clearly (confirming no unsaved work/backup is running in that session first) — never suggests rebooting the server or disabling Windows Firewall/NLA.
4. **Validation:** Confirms RDP login works again and reminds them to use **Sign out** instead of closing the window.
