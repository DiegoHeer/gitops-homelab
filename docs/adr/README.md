# Architectural Decision Records

Backfilled ADRs documenting the load-bearing decisions in this homelab.
All initial ADRs are `Accepted` as of 2026-04-18.

## Index

| # | Title | Status |
|---|---|---|
| [0001](0001-gitops-via-dococd.md) | GitOps via DocoCD (push-based) | Accepted |
| [0002](0002-docker-compose-over-k8s.md) | Docker Compose over Kubernetes | Accepted |
| [0003](0003-single-host-no-ha.md) | Single-host homelab, no HA | Accepted |
| [0004](0004-ansible-bootstrap-only.md) | Ansible reduced to bootstrap-only | Accepted |
| [0005](0005-sops-age-stack-secrets.md) | SOPS + age for stack secrets | Accepted |
| [0006](0006-ansible-vault-bootstrap-secrets.md) | Ansible Vault for bootstrap secrets | Accepted |
| [0007](0007-cloudflare-tunnel-external-exposure.md) | Cloudflare Tunnel over port-forward | Superseded by 0019 |
| [0008](0008-uv-replaces-poetry.md) | uv replacing Poetry for Python deps | Accepted |
| [0009](0009-molecule-for-role-testing.md) | Molecule for Ansible role testing | Accepted |
| [0010](0010-precommit-hooks-as-lint-gate.md) | Pre-commit hooks as local lint gate | Accepted |
| [0011](0011-category-action-commit-format.md) | `Category\|Action:` commit format | Accepted |
| [0012](0012-absolute-bind-mounts-services-data.md) | Absolute bind mounts under `/home/diego/services_data/` | Accepted |
| [0013](0013-external-home-server-network.md) | External `home_server_network` Docker network | Accepted |
| [0014](0014-traefik-v3-replaces-nginx-proxy-manager.md) | Traefik v3 replacing Nginx Proxy Manager | Accepted |
| [0015](0015-restic-zerobyte-backup-strategy.md) | Restic + Zerobyte for 3-2-1 backups | Accepted |
| [0016](0016-tailscale-for-ci-access.md) | Tailscale for CI → homelab access | Accepted |
| [0017](0017-lightweight-observability.md) | Lightweight observability over Prometheus stack | Accepted |
| [0018](0018-authelia-oidc-for-exposed-services.md) | Authelia OIDC for authenticating exposed services | Superseded by 0042 |
| [0019](0019-wildcard-tunnel-via-traefik.md) | Wildcard Cloudflare Tunnel via Traefik | Accepted |
| [0020](0020-cloudflare-dns-companion.md) | Cloudflare DNS sync via traefik-cloudflare-companion | Superseded by 0036 |
| [0021](0021-immich-data-media-location.md) | Immich media mounted at `/data` (upstream default) | Accepted |
| [0022](0022-ssh-over-dococd-api-for-debug-tooling.md) | SSH over the DocoCD API for debug tooling | Accepted |
| [0023](0023-netalertx-presence-detection.md) | NetAlertX for network presence detection into Home Assistant | Accepted |
| [0024](0024-gluetun-netns-orphan-detection.md) | Detect gluetun netns orphaning rather than self-heal it | Accepted |
| [0025](0025-netalertx-anonymous-mqtt.md) | NetAlertX publishes to mosquitto anonymously | Accepted |
| [0026](0026-docker-waits-for-data-disk-mounts.md) | Docker waits for data disk mounts, in two tiers | Superseded by 0030 |
| [0027](0027-netalertx-pinned-plugin-roster.md) | NetAlertX's plugin roster is pinned in git | Superseded by 0028 |
| [0028](0028-netalertx-loaded-plugins-env-var.md) | NetAlertX's plugin roster is pinned via the `LOADED_PLUGINS` env var | Accepted |
| [0029](0029-docker-log-rotation.md) | Docker log rotation via `daemon.json` | Accepted |
| [0030](0030-retire-hd3-data-disk.md) | Retire the hd3 data disk | Accepted |
| [0031](0031-rustfs-console-authelia-oidc.md) | RustFS console SSO via Authelia OIDC | Superseded by 0042 |
| [0032](0032-pause-stack-deploys-via-webhook-filter.md) | Pause stack deploys via `webhook_filter` | Superseded by 0033 |
| [0033](0033-scale-zero-to-take-services-out-of-service.md) | `scale: 0` to take services out of service | Accepted |
| [0034](0034-pricebuddy-postgres-and-env-file.md) | PriceBuddy runs on MySQL with `env_file`, not a mounted `.env` | Accepted |
| [0035](0035-ansible-starts-dococd-and-installs-tailscale.md) | Server-only Ansible that installs Tailscale and starts DocoCD | Accepted |
| [0036](0036-herald-replaces-cloudflare-companion.md) | Herald replaces traefik-cloudflare-companion | Accepted |
| [0037](0037-ha-mcp-read-only-for-ai-clients.md) | ha-mcp in read-only mode for AI clients | Superseded by 0038 |
| [0038](0038-ha-mcp-write-tools-enabled.md) | ha-mcp write tools enabled for AI clients | Accepted |
| [0039](0039-trmnl-screen-as-one-larapaper-recipe.md) | TRMNL screen as one LaraPaper recipe, applied by script | Accepted |
| [0040](0040-rustfs-single-disk-mode.md) | RustFS runs in single-disk mode on the OS SSD | Accepted |
| [0041](0041-public-dns-for-local-names-via-tailscale.md) | Public DNS points `*.local` at the server's Tailscale IP | Accepted |
| [0042](0042-pocket-id-replaces-authelia.md) | Pocket ID replaces Authelia as the OIDC provider | Accepted |
| [0043](0043-obsidian-livesync-and-claude-connector.md) | Obsidian notes sync through CouchDB, shared with a Claude connector | Accepted |
| [0044](0044-trmnl-trip-screen-skips-itself.md) | TRMNL trip screen as a second recipe that skips itself | Accepted |

## Adding a new ADR

1. Copy `template.md` to the next number (`NNNN-kebab-title.md`)
2. Fill Context / Decision / Consequences / Evidence
3. Set `Status: Accepted` when the decision is in effect
4. Add a row to the index above
5. If the new ADR supersedes an older one, update the older one's
   `Status` to `Superseded by NNNN` — never edit the decision itself
