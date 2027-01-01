# GitOps Homelab

[![Quality Check](https://github.com/DiegoHeer/gitops-homelab/actions/workflows/quality-check.yml/badge.svg)](https://github.com/DiegoHeer/gitops-homelab/actions/workflows/quality-check.yml)
[![Renovate enabled](https://img.shields.io/badge/renovate-enabled-brightgreen.svg)](https://developer.mend.io/github/DiegoHeer/gitops-homelab)
[![Last commit](https://img.shields.io/github/last-commit/DiegoHeer/gitops-homelab/main)](https://github.com/DiegoHeer/gitops-homelab/commits/main)

Personal homelab deployed GitOps-style on Ubuntu. Three pillars:

- **Ansible playbooks** for one-time host bootstrap (Docker, shared network, SOPS age key, cloudflared tunnel token, the DocoCD stack itself)
- **Docker Compose services** deployed **GitOps-style** by [DocoCD](https://github.com/kimdre/doco-cd) — a `git push` to `main` is the deploy
- **Restic backups** implementing the 3-2-1 backup rule (taken by Zerobyte, restored by the Ansible restore role, see ADR 0015)

## Documentation

- **[docs/getting-started.md](docs/getting-started.md)** — Adopting this repo for your own home server: what to fork, what to replace, what to generate.
- **[docs/adr/](docs/adr/)** — Architectural Decision Records. Why DocoCD, why SOPS+age, why no Kubernetes. The rationale record.
- **[docs/runbooks/](docs/runbooks/)** — Operational runbooks (written reactively).

## Project Structure

```
.doco-cd.yml        # Registry of DocoCD-managed stacks (one YAML doc per stack)
.sops.yaml          # age recipient for services/**/*.enc.env
bootstrap/gitops/   # DocoCD itself — Ansible-managed (can't redeploy itself)
services/           # Docker Compose stacks (12 DocoCD-managed categories)
roles/              # Ansible roles: system, docker_host, restore
playbooks/          # Playbooks: update_home_server.yml, restore_home_server.yml
molecule/           # Ansible role testing (one scenario per role)
.github/            # CI workflows and shared composite actions
```

### Services overview

| Category | Services |
|---|---|
| **Home Assistant** | Home Assistant, Mosquitto (MQTT), OpenThread Border Router, Matter Server, Doorbell Samba, NetAlertX |
| **Media** | Jellyfin, Seerr, Gluetun (VPN), qBittorrent, Prowlarr, Sonarr, Radarr, SABnzbd, Navidrome, Audiobookshelf, Grimmory + MariaDB |
| **Networking** | Traefik, Cloudflare Tunnel, Traefik–Pi-hole DNS sync |
| **Monitoring** | Beszel (+ agent), Dozzle, Portracker |
| **Storage** | Nextcloud + MariaDB, Rustfs |
| **Notes** | CouchDB (Obsidian LiveSync), Obsidian MCP connector |
| **Photos** | Immich (server + ML), Redis, PostgreSQL (VectorChord) |
| **Tools** | IT-Tools, BentoPDF, Docuseal, Tandoor + PostgreSQL, Speedtest Tracker, ConvertX, Linkding, Woonalert |
| **Collaboration** | Mattermost + PostgreSQL, Grist, Outline + PostgreSQL + Redis, DeckView |
| **Dashboards** | Homarr, Glance, LaraPaper (TRMNL BYOS) |
| **Security** | Frigate (NVR) |
| **Backups** | Zerobyte |


The DocoCD container itself lives at `bootstrap/gitops/` (not under `services/`) because DocoCD can't redeploy its own container — that stack is Ansible-managed.

The TRMNL screens are LaraPaper recipes stored in LaraPaper's database, so DocoCD doesn't deploy them either: their source lives in `services/dashboards/larapaper/recipes/` and is applied with `services/dashboards/larapaper/recipes/apply.sh setup`. The normal screen shows weather and calendar. When a trip to an unusual place is near, it says so, and a short click on the device's button shows the travel options. Routes come from [Transitous](https://transitous.org/sources/) (data © OpenStreetMap contributors and others).

---

## How deploys work

1. Edit a `services/<category>/docker-compose.yaml` (or its SOPS-encrypted `secrets.enc.env`).
2. Commit + push to `main`.
3. GitHub webhook → DocoCD on the home server.
4. DocoCD clones the repo, decrypts any `*.enc.env` files with the host's age key, and runs `docker compose up -d` for each stack registered in `.doco-cd.yml`.

Only pushes to `main` trigger a reconcile — every stack in `.doco-cd.yml` pins `webhook_filter: "^refs/heads/main$"`. Pushes to feature or Renovate branches are ignored.

Runtime state (SQLite DBs, uploaded files, app config) lives at absolute host paths under `/home/diego/services_data/<category>/<service>/`, so stacks can be torn down and recreated without touching user data. Compose bind mounts reference those absolute paths.

### Adding a new stack

1. Create `services/<new>/docker-compose.yaml`. Use absolute paths under `/home/diego/services_data/<new>/` for runtime state.
2. Add secrets as `services/<new>/secrets.enc.env` (see SOPS section below).
3. Append to `.doco-cd.yml`:
   ```yaml
   ---
   name: <new>
   working_dir: services/<new>
   webhook_filter: "^refs/heads/main$"
   ```
4. Commit + push. DocoCD reconciles.

### Removing a stack

Delete the `---` block from `.doco-cd.yml` and the `services/<name>/` tree. Commit + push. DocoCD stops and removes the containers. Named volumes and absolute-path bind mounts are preserved by default.

### Taking a service out of service

To stop a service without deleting its definition, scale it to zero:

```yaml
  frigate:
    scale: 0
```

DocoCD keeps reconciling the stack, so the container is removed on the next deploy and stays gone until the line does. Runtime state under `/home/diego/services_data/` and named volumes survive untouched; the image may be pruned once nothing uses it, so re-enabling re-pulls it. Scaling *every* service in a stack to zero takes the whole stack down — its network and volumes still exist.

`webhook_filter` is a different tool for a different job. Pointing it at a ref that never exists (`^refs/heads/__paused__$`) makes DocoCD skip the stack while its containers keep running — useful to hold config drift back, useless if the goal is for something to stop. See [ADR 0033](docs/adr/0033-scale-zero-to-take-services-out-of-service.md).

### Exposing a service publicly (Cloudflare Tunnel)

External access is controlled entirely in git by the service's Traefik router
hostname — no Cloudflare dashboard work (see [ADR 0019](docs/adr/0019-wildcard-tunnel-via-traefik.md)):

- **Local-only** (default): the service's Traefik router matches
  `svc.local.dynabase.nl`. Resolved by Pi-hole on the LAN; never traverses the tunnel.
  Away from home, public DNS resolves it to the server's Tailscale IP, so it works
  over Tailscale on any network (see [ADR 0041](docs/adr/0041-public-dns-for-local-names-via-tailscale.md)).
- **Public**: add a second router matching `svc.dynabase.nl` with
  `entrypoints=https` and `tls=true` (follow the `*-external` pattern, e.g. seerr).
  The tunnel's wildcard ingress routes it to Traefik, and `herald`
  auto-creates the proxied Cloudflare DNS record (see [ADR 0036](docs/adr/0036-herald-replaces-cloudflare-companion.md))
  — no dashboard, no manual DNS.
- **Public for a Claude connector**: also add the host to the Cloudflare WAF skip rule
  `Allow Anthropic claude.ai MCP connector`. Without it, the continent block stops Anthropic's servers.
  For `obsidian-mcp`, the block rule also limits the login page to the Netherlands, because its wrong-password
  lockout counts attempts from everyone together.

Because `*.dynabase.nl` is a catch-all to Traefik, **any** bare-hostname router is
immediately public — review exposure at PR time. Unmatched public hostnames 404.

### Debugging a stack or container

`scripts/doco.sh`, and the `Makefile` wrapping it, drive the home server over
`DOCKER_HOST=ssh://server`. No DocoCD API involved — see
[ADR 0022](docs/adr/0022-ssh-over-dococd-api-for-debug-tooling.md).

```bash
make restart media          # restart a whole stack
make restart jellyfin       # restart a single container
make stop media ai          # several at once
make mounts immich_server   # list mounts, flagging missing/empty bind sources
make restart media DRY=1    # resolve only, change nothing
```

Names resolve automatically against live Docker state. If a name is both a stack
and a container, pass `KIND=stack` or `KIND=container`.

`DRY=` and `KIND=` are Make variables rather than flags because `--dry-run`
collides with Make's own option of that name and `--stack` makes Make abort.
`0`, `false`, `no` and `off` count as unset. Calling the script directly takes
the real flags — `./scripts/doco.sh --help`.

`mounts` flags bind sources that are **empty**, not just missing: Compose
defaults to `create_host_path: true`, so a typo'd host path is silently created
as an empty directory and the container starts up looking healthy with no data.
An empty mount is not automatically a bug — it is a hint worth checking.

#### Speed

Every `docker` call over `DOCKER_HOST=ssh://` is its own SSH handshake, so the
script is written to minimise them: the whole container inventory is fetched in
one `docker ps`, mounts use one `docker inspect` for the entire stack, and all
bind-path probing for a stack goes out in a single SSH round trip.

What remains is dominated by handshake latency, and that dominates *everything* —
a cold `ssh server true` has been measured at 30s+ from a laptop. Reuse the
connection; add to `~/.ssh/config`:

```
Host server
    ControlMaster auto
    ControlPath ~/.ssh/cm-%r@%h:%p
    ControlPersist 10m
```

Every call after the first then rides the existing connection — measured at ~32s
cold versus ~1.5s multiplexed. If `doco.sh` feels slow, this is why, and this is
the fix; there is nothing left to shave inside the script.

#### Shared network namespaces

Five services in `services/media/` run on `network_mode: service:gluetun`.
Restarting gluetun gives it a fresh network sandbox; anything sharing the old one
is left with no `eth0`, no routes and no DNS — and does **not** exit. Their
healthchecks only probe `localhost`, which still succeeds, so `docker ps` reports
every one of them healthy through a total outage. Never trust health status for
those five.

`restart`/`start` therefore run in two phases: the namespace provider first, then
a wait until it is genuinely healthy, then everything else. If the provider does
not come back within `HEALTH_TIMEOUT` (default 90s) the dependents are left
untouched rather than orphaned. `stop` is a single flat call — `docker stop`
parallelises across containers, so ordering it would be theatre, and orphaning is
moot when everything is going down anyway.

#### DocoCD reconciliation

DocoCD reconciles on `events: ["unhealthy"]` by default, auto-restarting a
container up to `restart_limit` (5) times per `restart_window` (300s) — see the
[v0.103.0 deploy settings](https://doco.cd/v0.103/Deploy-Settings/#reconciliation-settings).
None of our stacks set `reconciliation`, so this rests entirely on the upstream
default; re-check it on a DocoCD upgrade.

This is a known limitation of debugging here rather than something with a clean
remedy: turning it off means setting `reconciliation: false` in `.doco-cd.yml`,
which needs a commit to `main` — exactly the friction this tooling exists to
avoid. For a short session, prefer `stop`, which is not a reconciliation trigger
and will not be reverted.

Redeploys are not part of this tooling — use the `Reconcile DocoCD` workflow
(`workflow_dispatch`) to reconcile every stack from `main` without a new commit.

### Checking container health

`scripts/dockcheck.sh`, fronted by `make status`, prints one row per container
across every stack. Like `doco.sh` it reaches the host over
`DOCKER_HOST=ssh://server` when run from anywhere but the server itself.

```bash
make status                 # every container in every stack
make status media           # one stack
make status jellyfin        # one container
make status media ai        # several at once
```

Names resolve against the **repo manifest** — `.doco-cd.yml` plus each stack's
compose file — not against live Docker state. That is the point: a container
that has vanished entirely still appears as `missing` under its stack, which
resolving against Docker could never show. It also means there is no
`KIND=stack|container` here. The command only reads, so a name that is both a
stack and a container matches both rather than demanding disambiguation;
`DRY=` and `KIND=` are rejected outright rather than silently ignored. An
unknown name is a hard error, because filtering it away would print an empty
table and `0 healthy, 0 problems` — which reads as success.

The script is standalone by design: it fetches the stack list and compose files
from the public repo at runtime, so it runs on any host with no clone. The
corollary is that **it reads `main`, not your working tree** — running
`make status` from a feature branch checks main's stack list. Point
`REPO_RAW_URL` elsewhere to override.

`dockcheck.sh` exits 0 when everything is healthy, 1 when something is not, and
2 when the check could not run at all. Through Make the printed `*** [status]
Error N` line mirrors that code, but Make's own exit status is always 2 on any
recipe failure — so `make status && ...` chains correctly, while branching on
the exact code means calling `./scripts/dockcheck.sh` directly.

Status is derived, not read off `docker ps`: a container whose cumulative
restart count is above three and that last started within ten minutes is
reported as `crash-loop` even while its healthcheck says healthy. That is
deliberately a cheap approximation, not a rate — a long-lived container that
accumulated four restarts over months and is then restarted by hand reads as
`crash-loop` for ten minutes. Note the gluetun caveat above — the five services
sharing its network namespace report healthy through a total outage, and no
status tool can see through that.

---

## Ansible

Used for host bootstrap only. After the host is set up, Ansible is not in the service-deploy loop (except for the `bootstrap/gitops/` stack itself).

### Requirements

- Ubuntu 24.04 (other versions/distros untested)
- Python >= 3.14
- uv >= 0.6.0

### Setup

1. Install packages and Ansible Galaxy roles:
   ```bash
   uv sync
   uv run ansible-galaxy install -r requirements.yml
   ```
2. Create a `.vault_key` file in the repo root with your Ansible vault password.

### What the `docker_host` role does

- Installs Docker (`packages.yml`).
- Creates the external `home_server_network` bridge (`network.yml`).
- Plants the SOPS age key at `~/.config/sops/age/keys.txt` from `vault_sops_age_key` (`gitops.yml`).
- Plants the cloudflared tunnel token at `~/.config/cloudflared/tunnel_token` from `vault_cloudflared_tunnel_token`.
- Creates `/home/diego/services_data/`.
- Renders the `bootstrap/gitops/` stack's `.env` file from `vault_docker_host_env.gitops` and syncs its compose file to `~/bootstrap/gitops/`.
- Starts that stack. A merged `bootstrap/**` change (including Renovate's auto-merged DocoCD bumps) therefore redeploys DocoCD on the next Configure Home Server run (ADR 0035).

The `system` role creates the user, installs base packages and installs Tailscale with `tailscaled` enabled. `tailscale up` stays manual.

Everything else (14 categories) is DocoCD's job.

### Playbooks

- **update_home_server.yml** — runs the `system` + `docker_host` roles against the home server and starts DocoCD. Deployed via the **Configure Home Server** GitHub Actions workflow on every push to `main` that touches Ansible, and available via `workflow_dispatch`.
- **restore_home_server.yml** — runs `system` + `restore` + `docker_host` roles. Deployed via the **Restore Home Server** workflow (manual only).

Both workflows share a composite action (`.github/actions/setup-ansible/`) that handles Python/uv setup, Galaxy roles, vault key, SSH, and Tailscale connectivity.

### Testing

Testing is done with [Molecule](https://ansible.readthedocs.io/projects/molecule/). Available scenarios: `system`, `restore`, `docker_host`.

```bash
molecule test -s <role>        # full sequence
molecule converge -s <role>    # apply only
molecule login -s <role>       # shell into test container
molecule destroy -s <role>     # tear down
```

### Linting

```bash
uv run yamllint .
uv run ansible-lint
```

---

## Secret management

There are two classes of secret with different handling.

### Per-stack service env — SOPS + age (committed to git)

Each DocoCD-managed stack has a `services/<cat>/secrets.enc.env` (or per-service split like `services/tools/pricebuddy.enc.env`). It's encrypted with the age recipient in [`.sops.yaml`](.sops.yaml); only someone with the secret age key can decrypt. The host has that key because Ansible plants it from vault on bootstrap.

Edit directly with SOPS:

```bash
sops services/<category>/secrets.enc.env
```

Put **final container env var names** in these files. Compose's `${VAR}` interpolation does not read `env_file` contents, so `environment: - X=${Y}` with `Y` in env_file resolves to empty.

### Host-level bootstrap secrets — Ansible vault

Used only for secrets that must be present **before** DocoCD can run:

| Vault file | Contents |
|---|---|
| `roles/system/vars/main/vault.yml` | User password (`vault_password`) |
| `roles/restore/vars/main/vault.yml` | Backup/restore credentials |
| `roles/docker_host/vars/main/env_vault.yml` | `vault_sops_age_key`, `vault_cloudflared_tunnel_token`, `vault_docker_host_env.gitops` (only the `gitops/` stack's env) |

Editing:

```bash
uv run ansible-vault view roles/<role>/vars/main/vault.yml
uv run ansible-vault edit roles/<role>/vars/main/vault.yml
```

---

## Docker Compose conventions

- Files at `services/<category>/docker-compose.yaml`; container names snake_case matching the service key.
- All services on the external `home_server_network` bridge.
- **Runtime state** uses absolute bind mounts under `/home/diego/services_data/<category>/<service>/`.
- **Static config checked into git** uses relative bind mounts from the compose dir (e.g. `./traefik/traefik.yml:/traefik.yml:ro`); DocoCD serves these from its clone. Consider the `cd.doco.deployment.recreate.ignore` label where a SIGHUP reload is nicer than a container recreate.
- Media volumes at `/media/hd1-3/`.
- VPN-routed services use `network_mode: service:gluetun`.
- Healthchecks on every service (curl/wget, 30s interval, 10s timeout).
- Restart policy: `unless-stopped`.
- Env from `env_file: secrets.enc.env` (or per-service `.enc.env`).

---

## License

[MIT](LICENSE)
