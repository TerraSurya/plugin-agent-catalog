# Security Policy

## Supported Versions

`plugin-agent-catalog` is actively maintained on the `main` branch. Security fixes are applied to `main` and included in subsequent catalog snapshots.

## Reporting a Vulnerability

Please **do not** report security vulnerabilities, leaked credentials, or unsafe wrapper/script findings in public issues or discussions.

Use GitHub **Private Vulnerability Reporting** on this repository:
<https://github.com/TerraSurya/plugin-agent-catalog/security/advisories/new>

Include:
1. Affected plugin wrapper, launcher script, or target platform.
2. Steps to reproduce or a minimal proof of concept.
3. Expected vs. actual security impact (e.g., command injection, path traversal, secret exposure, supply-chain compromise).
4. Any suggested mitigation or upstream advisory link.

## Scope & Supply-Chain Boundaries

- Wrappers can invoke local CLIs, helper scripts, and MCP servers. Review any third-party upstream source, script, or MCP pin before enabling or installing it.
- Never commit API keys, OAuth tokens, `.env` files, or personal credentials to this repository.
- Third-party MCP servers without explicit redistribution licenses are **not** vendored in this repository; users fetch and build them locally from their upstream sources.
