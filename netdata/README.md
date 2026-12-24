# Netdata

This component defines native Netdata monitoring for the homelab.
The [architecture](docs/NETDATA_DEPLOYMENT_PLAN.md) governs the design.
Use [operations](docs/OPERATIONS.md) to prepare an installation or recover it.
The [change record](../changes/2026-12-14-netdata/WORK.md) tracks qualification
and rollout. Definitions here do not establish live service.

For fresh installations and updates, supply the package comparison tool
with the expected digest from the independently reviewed record. Use the
same identity for the covered comparison without another operator prompt.
A match alone grants no installation or removal authority.

Inventory and package preparation belong to
[server configuration](../../homelab-server-configs/foundation/README.md#netdata).
The adjacent checkout must retain that repository name.
Only hand-authored templates, non-secret defaults, procedures and tests belong here.
Keep private inputs, rendered files and receipts outside both repositories.

For local Codex access, see [Netdata Cloud MCP](docs/CODEX_MCP.md).

[Podman and Caddy host qualification](workloads/README.md) covers W-057 and W-058.
