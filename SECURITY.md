# Security policy

## Reporting a problem

If a playbook, guide or prompt could lead an agent to run an unsafe command, leak a secret, or follow injected instructions, please report it privately through GitHub's **Report a vulnerability** button on the Security tab, rather than opening a public issue.

Please include the file, the input that triggered the problem (sanitized), and what the agent did.

## Scope

- Unsafe or irreversible commands missing a `[CHANGE]` tag, minimum profile or undo
- Gaps in the never-run lists or the security stop-block
- Prompt-injection paths when the skills run inside CI or read untrusted text

This repository contains instructions for AI agents, not running services, so there is no bug bounty.
