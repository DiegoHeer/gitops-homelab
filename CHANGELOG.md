# Changelog

All notable changes to this homelab are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning uses CalVer (`YYYY.MM.N`).
## [2027.01.0] - 2027-01-01

### Added

- Services|Add: included deckview for sharing slide decks
- Config|Add: ADR 0041 public DNS for *.local via Tailscale
- Config|Add: ADR 0042 Pocket ID replaces Authelia as OIDC provider
- Services|Add: included pocket_id OIDC provider next to authelia
- Config|Add: added Pocket ID admin MCP server to .mcp.json
- Services|Add: included anchor for personal notes
- Services|Add: connected PriceBuddy login to Pocket ID
- Services|Add: connected LaraPaper login to Pocket ID
- Services|Add: connected Homarr login to Pocket ID
- Services|Add: connected Tandoor login to Pocket ID
- Services|Add: connected Radarr login to Pocket ID
- Services|Add: connected Dozzle login to Pocket ID
- Services|Add: included woonalert for rental home alerts

### Changed

- Config|Update: regenerate CHANGELOG for 2026.12.0
- Services|Update: widened gluetun server pool to Amsterdam, Brussels and Frankfurt
- Config|Update: added deckview OIDC client to authelia
- Config|Update: listed outline in the README services table
- Config|Update: bumped deckview to 1.1.0
- Services|Update: moved pocket_id to the pocketid.dynabase.nl subdomain
- Services|Migrate: moved linkding login from authelia to pocket_id
- Services|Migrate: moved rustfs console login from authelia to pocket_id
- Services|Migrate: moved grist login from authelia to pocket_id
- Services|Migrate: moved outline login from authelia to pocket_id
- Services|Migrate: moved deckview login from authelia to pocket_id
- Config|Update: renamed the admins group to homelab in the rustfs comment
- Config|Update: tracked pocket-id releases instead of authelia in glance
- Config|Update: accepted ADR 0042 and superseded ADRs 0018 and 0031
- Config|Update: raised the outline upload limit to 25 MB
- Services|Update: disabled the pocket_id analytics heartbeat
- Services|Refactor: removed the pocket_id proxy comments
- Ansible|Update: replaced the rejected R2 key of the restore role with a read-only key
- Services|Update: updated Radarr to 7.1.2
- Services|Update: let Grimmory reach Pocket ID on the LAN
- Services|Update: let Zerobyte trust Pocket ID
- Services|Update: set woonalert to version 0.1.0
- Services|Update: set woonalert to version 0.1.1
- Services|Update: set woonalert to version 0.2.1
- Services|Update: set woonalert to version 0.2.2
- Services|Update: set woonalert to version 0.4.0
- Services|Update: set woonalert to version 0.6.0
- Services|Update: set woonalert to version 0.6.2

### Fixed

- Services|Fix: switched gluetun to its built-in healthcheck and Netherlands-only servers
- Config|Fix: let deckview send its client secret in the token request body
- Config|Fix: raised the traefik https read timeout to 600s
- Infrastructure|Fix: lint job uses the cached galaxy roles instead of downloading them again
- Infrastructure|Fix: molecule uses the cached galaxy roles instead of downloading them again
- Services|Fix: logged real client IPs in pocket_id behind traefik and the tunnel
- Services|Fix: gave pocket_id a writable cache folder
- Ansible|Fix: restored backups without a repository lock so a read-only key works
- Services|Fix: use https for the Zerobyte OIDC callback
- Services|Fix: point the Beszel agent at the local hub address

### Removed

- Services|Remove: removed authelia now that every app logs in through pocket_id
- Config|Remove: dropped OIDC_LOGOUT_URL from deckview, 1.1.2 ends the pocket_id session itself
- Services|Remove: dropped anchor after trial
- Services|Remove: removed romm and the games stack

## [2026.12.0] - 2026-12-01

### Added

- Config|Add: ADR 0040 for rustfs single-disk mode
- Services|Add: included outline as shared knowledge base

### Changed

- Config|Update: regenerate CHANGELOG for 2026.11.0
- Config|Update: upgraded rustfs from 1.0.0-alpha.94 to 1.0.5
- Services|Migrate: moved rustfs to single-disk mode
- Services|Update: capped rustfs memory at 2G
- Config|Update: disabled renovate auto-merge for rustfs
- Config|Update: added outline OIDC client and jeroenesseveld user to authelia

### Fixed

- Services|Fix: bypassed rustfs 1.0.5 distinct-disk check for single-disk volumes
- Services|Fix: allowed rustfs OIDC calls to the LAN-resolved Authelia origin
- Services|Fix: pointed rustfs logs mount at the 1.0.x log directory
- Services|Fix: removed nonexistent le certresolver from uptime-kuma

### Removed

- Services|Remove: removed filebrowser from storage stack
- Services|Remove: removed n8n and the ai stack
- Services|Remove: removed penpot and the design stack

## [2026.11.0] - 2026-10-29

### Added

- Services|Add: added glance homelab page with releases widget for 12 self-hosted apps
- Ansible|Add: install Tailscale and enable tailscaled in system role
- Ansible|Add: start DocoCD stack from docker_host role
- Config|Add: ADR 0035 server-only Ansible, DocoCD started by Ansible, restores via Zerobyte
- Ansible|Add: restored restore role and workflow, molecule on ubuntu 26.04
- Ansible|Add: docker_host daemon config extras, molecule checks log rotation, mount order and apprise health
- Infrastructure|Add: ADR 0036 for Herald superseding ADR 0020
- Services|Add: linkding bookmark manager with Authelia OIDC login
- Config|Add: included homarr MCP server
- Config|Add: included syncing-homarr skill with board helper script
- Services|Add: included ha-mcp in read-only mode for Home Assistant MCP access
- Config|Add: registered home-assistant MCP server on the read-only endpoint
- Services|Add: included larapaper as TRMNL BYOS server
- Services|Add: added TRMNL recipe test harness and rain logic
- Services|Add: added TRMNL recipe weather logic
- Services|Add: added TRMNL recipe KNMI warnings logic
- Services|Add: added TRMNL recipe calendar logic
- Services|Add: added TRMNL weather + calendar layout and fixture renders
- Services|Add: added TRMNL recipe setup with calendar SOPS secret
- Config|Add: recorded ADR 0039 and the TRMNL apply step in the README

### Changed

- Config|Update: regenerate CHANGELOG for 2026.10.0
- Services|Migrate: moved glance config into git with read-only mount
- Ansible|Update: bumped haxorof.docker_ce to 6.2.2 for ubuntu 26.04 support
- Ansible|Update: run molecule on ubuntu 26.04
- Ansible|Refactor: removed unused ordered-mount support from docker_host
- Config|Update: docs reflect slimmed Ansible roles
- Config|Update: ADR 0035 keeps the restore role, ADR 0015 accepted again
- Config|Update: docs list the restore role again
- Ansible|Update: molecule Tailscale source matches the live file
- Ansible|Update: molecule runs on ubuntu 26.04 and 24.04
- Config|Update: ADR 0035 covers deploy race, Apprise swap and dropped settings
- Config|Update: getting-started adds the tailscale up step
- Services|Refactor: home assistant dongles use stable by-id paths
- Services|Migrate: replaced deleted traefik-cloudflare-companion image with nfrastack/herald
- Config|Update: listed linkding in the README services table
- Services|Update: rotated linkding OIDC client secret and added it to tools secrets
- Config|Update: referenced syncing-homarr skill in CLAUDE.md
- Config|Update: held mysql on 8.4 LTS and mariadb on 12.x LTS in Renovate
- Services|Update: gave beszel-agent D-Bus access for systemd service monitoring
- Services|Update: enabled ha-mcp write tools
- Config|Update: pointed home-assistant MCP at the full endpoint
- Services|Update: disabled larapaper registration after account setup

### Fixed

- Services|Fix: repaired broken glance weather, market symbols and dead feeds
- Services|Fix: showed one video per row on phones in glance videos widget
- Services|Fix: showed two videos per row on phones via screen-width rule in glance
- Ansible|Fix: Tailscale keyring refreshes and apt cache is reused
- Config|Fix: addressed review comments on syncing-homarr script
- Config|Fix: closed gaps found by syncing-homarr skill tests
- Config|Fix: removed committed pycache and ignored __pycache__
- Services|Fix: removed public nextcloud router until PHP is patched for php2shell
- Services|Fix: restored public nextcloud router now that the image ships PHP 8.5.12
- Services|Fix: addressed TRMNL recipe logic review comments
- Services|Fix: addressed TRMNL screen review comments

### Removed

- Ansible|Remove: removed restore role and workflow (migration uses plain copy)
- Ansible|Remove: removed projects role (workstation setup, not server)
- Ansible|Remove: dropped linuxbrew, tmux, oh-my-posh, flatpak and snapd from system role
- Config|Remove: dropped stale terraform and tests entries from gitignore

## [2026.10.0] - 2026-09-29

### Added

- Config|Add: scoped nextcloud MCP server to this repo via .mcp.json
- Services|Add: RustFS console SSO via Authelia OIDC
- Config|Add: documented how to pause a DocoCD stack (ADR 0032)
- Services|Add: pricebuddy price tracker with postgres and scraper
- Config|Add: ADR for pricebuddy postgres and env_file choices
- Config|Add: ADR 0035 supersedes 0034, pricebuddy on mysql

### Changed

- Config|Update: regenerate CHANGELOG for 2026.09.0
- Config|Update: paused ai, design and games stack deploys
- Services|Update: paused frigate deploys behind an inactive Compose profile
- Config|Refactor: trimmed the pause comments to why, not what
- Services|Update: scaled ai, design, games and frigate to zero
- Services|Migrate: pricebuddy from postgres to mysql (fixes JSON operator 500s)
- Config|Refactor: fold pricebuddy mysql decision into ADR 0034, drop 0035

### Fixed

- Services|Fix: RustFS OIDC client uses client_secret_post token auth
- Services|Fix: pricebuddy healthcheck uses curl (image has no wget)

### Removed

- Services|Remove: removed changedetection from tools stack

## [2026.09.0] - 2026-08-31

### Added

- Services|Add: mounted photo backups as read-only immich external library
- Services|Add: NetAlertX network presence detection for Home Assistant
- Config|Add: ignored .claude/worktrees/ scratch directory
- Config|Add: added DocoCD debug tooling design spec
- Config|Add: added DocoCD debug tooling implementation plan
- Config|Add: added doco.sh skeleton with verb dispatch and usage
- Config|Add: added stack and container name resolution to doco.sh
- Config|Add: added restart, stop and start verbs to doco.sh
- Config|Add: added mounts verb flagging missing and empty bind sources
- Config|Add: added Makefile front door for doco.sh
- Config|Add: added ADR 0021 and README docs for doco.sh debug tooling
- Infrastructure|Add: added shellcheck job to the quality check workflow
- Services|Add: netns orphan detection to gluetun-routed service healthchecks
- Infrastructure|Add: ADR 0023 and recovery runbook for gluetun netns orphaning
- Infrastructure|Add: ordered docker start after the data disk mounts
- Ansible|Add: docker daemon log rotation via daemon.json
- Config|Add: ADR 0027 for docker log rotation
- Services|Add: netalertx MQTT and subnet scan configuration
- Config|Add: ADR 0024 for netalertx anonymous MQTT access
- Infrastructure|Add: added name filtering and usage output to dockcheck.sh
- Config|Add: added status verb to the Makefile front door
- Ansible|Add: compress rotated docker logs
- Ansible|Add: guard the docker restart on required mounts
- Config|Add: ADR 0028 superseding 0027 on how the plugin roster is pinned
- Services|Add: gave zerobyte access to hd2
- Config|Add: ADR 0030 retiring the hd3 data disk
- Services|Add: included convertx for local file conversion

### Changed

- Config|Update: regenerate CHANGELOG for 2026.08.0
- Services|Update: exposed docuseal externally via Cloudflare tunnel (#192)
- Services|Migrate: moved immich media mount to upstream /data path
- Services|Refactor: moved immich postgres data to a services_data bind mount
- Config|Update: documented namespace, reconciliation and ssh speed caveats
- Services|Refactor: moved nextcloud mariadb data to a services_data bind mount
- Services|Update: gated media VPN dependents on gluetun health with fast-converging healthcheck
- Infrastructure|Update: recorded verified host-reboot and VPN-reconnect behaviour in ADR 0024
- Services|Refactor: moved netalertx APP_CONF_OVERRIDE from secrets to compose
- Config|Update: recorded override precedence and full ADR 0023 correction in ADR 0025
- Services|Refactor: trimmed netalertx compose comments to the non-obvious why
- Config|Update: documented make status and dockcheck.sh in README
- Config|Update: ADR 0028 consequences for the docker daemon restart
- Services|Update: tightened netalertx arp-scan to */5
- Services|Refactor: moved rustfs object data off hd3 to services_data
- Services|Refactor: moved frigate recording from hd3 to hd2
- Config|Update: dropped hd3 from the getting-started prerequisites
- Config|Update: documented convertx in the services overview

### Fixed

- Config|Fix: restart namespace providers before dependents in doco.sh
- Config|Fix: DRY=0 no longer performs a dry run in the Makefile
- Infrastructure|Fix: run the pinned shellcheck hook in CI instead of the runner's
- Services|Fix: enabled mariadb auto-upgrade for nextcloud database
- Services|Fix: pointed sabnzbd healthcheck at its own port 8085 instead of qbittorrent's 8080
- Services|Fix: bounded gluetun ping probe and documented deploy blast radius in ADR 0024
- Services|Fix: guarded hd3 bind mounts against an unmounted disk
- Infrastructure|Fix: made the mount-ordering conditionals boolean
- Infrastructure|Fix: probe the docker daemon instead of inferring it from empty inspect output
- Config|Fix: corrected make exit-code and crash-loop wording in README
- Services|Fix: loaded the MQTT plugin so netalertx actually publishes
- Services|Fix: set netalertx LOADED_PLUGINS via its own env var

### Removed

- Config|Remove: dropped design spec and implementation plan from doco.sh change
- Services|Remove: dropped healthcheck comments already covered by ADR 0023
- Services|Remove: dropped superseded services/dockcheck.sh predecessor
- Services|Remove: dropped the hd3 bind mounts from beszel, filebrowser and zerobyte
- Ansible|Remove: emptied docker_host_ordered_mounts after retiring hd3

## [2026.08.0] - 2026-07-29

### Added

- Config|Add: ADR 0018 and implementation plan for Authelia OIDC
- Services|Add: Authelia OIDC provider in security stack
- Services|Add: Authelia users diegoheer and super
- Services|Add: configured SMTP email for Mattermost via Gmail relay
- Infrastructure|Add: cloudflare wildcard tunnel design spec
- Infrastructure|Add: cloudflare wildcard tunnel implementation plan
- Infrastructure|Add: request *.dynabase.nl wildcard cert on Traefik
- Infrastructure|Add: ADR 0019 wildcard tunnel via Traefik, supersede 0007
- Infrastructure|Add: document public-exposure convention in README
- Config|Add: design spec for moving grist to collaboration stack
- Config|Add: implementation plan for moving grist to collaboration stack
- Services|Add: external Traefik routers for immich, seerr, audiobookshelf, nextcloud, rustfs, tandoor, romm
- Services|Add: Traefik router labels to mattermost service
- Services|Add: Home Assistant external Traefik route (homeassistant.dynabase.nl)
- Services|Add: public Traefik routers for grist and authelia
- Services|Add: traefik-cloudflare-companion for automatic Cloudflare DNS sync
- Infrastructure|Add: ADR 0020 for Cloudflare DNS companion; document auto-DNS in README
- Services|Add: CF_TOKEN (reuses cert-resolver token) for traefik-cloudflare-companion
- Services|Add: added speedtest tracker to tools stack
- Config|Add: added speedtest tracker design spec

### Changed

- Config|Update: regenerate CHANGELOG for 2026.07.0
- Services|Migrate: Grist authentication to Authelia OIDC, tunnel-only
- Services|Update: Authelia Gmail SMTP notifier replacing filesystem
- Config|Update: mark ADR 0018 Accepted
- Services|Refactor: drop stale comment from Authelia service
- Services|Update: make Authelia user diegoheer an admin
- Config|Update: bumped Mattermost to 11.9.0 for Boards plugin support
- Services|Refactor: remove grist from tools stack ahead of collaboration move
- Services|Migrate: move grist to collaboration stack
- Config|Update: record grist under collaboration in services overview
- Services|Refactor: rename mattermost router to mattermost-external for naming consistency
- Infrastructure|Update: ADR 0020 — reuse cert-resolver token, poll-only detail
- Config|Update: allowed ntfy.sh origin for zerobyte notification webhooks
- Config|Update: added speedtest tracker to services overview

### Fixed

- Services|Fix: drop Authelia default_redirection_url causing post-login 525
- Services|Fix: default_policy two_factor to expose Authelia passkey registration
- Services|Fix: skip Grist OIDC end_session_endpoint (Authelia omits it), fixes startup crash
- Infrastructure|Fix: address plan review — DNS-sync LAN caveat, PR 2a/2b split, verification fixes
- Infrastructure|Fix: avoid nested-backtick markdown in plan README snippet
- Infrastructure|Fix: clean ADR 0019 markdown span and clarify Evidence scope
- Config|Fix: enable Traefik file-provider watch so config.yml routes hot-reload
- Services|Fix: correct companion config — global TARGET_DOMAIN + poll-only (empty ENABLE_DOCKER_POLL)
- Config|Fix: dropped stale homepage entry from dashboards README row

### Removed

- Config|Remove: drop implementation plan doc from repo
- Services|Remove: Authelia user diego (diego.heer@odido.nl)
- Infrastructure|Remove: exclude superpowers planning docs from repo
- Config|Remove: drop grist migration planning docs from this PR (deferred to a later docs PR)
- Services|Remove: dropped databasus from backups stack
- Services|Remove: dropped hermes_agent and claudebox from ai stack
- Services|Remove: dropped homepage from dashboards stack
- Services|Remove: dropped dash from dashboards stack
- Config|Remove: dropped speedtest tracker design spec

## [2026.07.0] - 2026-06-29

### Changed

- Config|Update: regenerate CHANGELOG for 2026.06.0

### Removed

- Services|Remove: temporarily disabled hermes_agent to free resources

## [2026.06.0] - 2026-05-25

### Added

- Config|Add: included manual workflow to trigger DocoCD reconcile
- Services|Add: included mattermost for team communication
- Services|Add: enabled push notifications for mattermost mobile apps
- Services|Add: included hermes agent and webui for AI assistant
- Services|Add: included claudebox sidecar for Claude Code access via MCP
- Services|Add: included penpot for collaborative design

### Changed

- Config|Update: regenerate CHANGELOG for 2026.05.0
- Services|Update: switched mattermost to external access via Cloudflare Tunnel
- Config|Update: reduced Renovate frequency, disabled digests, isolated major PRs
- Config|Update: pinned latest-only images to versioned tags
- Config|Update: trigger doco-cd redeploy after n8n_postgres fix
- Services|Update: activated claudebox OAuth token for Claude subscription
- Config|Update: registered design stack in DocoCD and Renovate

### Fixed

- Config|Fix: added missing X-GitHub-Event header to DocoCD reconcile workflow
- Config|Fix: set before to null SHA so DocoCD skips commit diff on reconcile
- Services|Fix: use mmctl for mattermost healthcheck instead of curl
- Services|Fix: fixed hermes healthcheck and enabled gateway API server
- Services|Fix: added missing HERMES_WEBUI_STATE_DIR env var
- Config|Fix: corrected hermes-agent and hermes-webui version tags
- Services|Fix: updated n8n_postgres mount path for postgres 18+ layout
- Services|Fix: shared hermes-agent source with webui via named volume
- Services|Fix: added agent source volume for hermes webui connectivity
- Services|Fix: corrected claudebox API mode activation and volume path
- Services|Fix: corrected claudebox projects volume path to lowercase
- Services|Fix: added hostnames for penpot internal DNS resolution
- Services|Fix: resolved penpot startup dependency cycle and MCP healthcheck port
- Services|Fix: switched penpot from hostname to network aliases for DNS resolution
- Services|Fix: added MCP network alias, TCP healthcheck, and frontend dependency

### Removed

- Services|Remove: removed profilarr from media stack
- Services|Remove: removed paperclip from ai stack
- Config|Remove: stripped stale digest pins from all compose files
- Services|Remove: removed hermes webui service

## [2026.05.0] - 2026-04-30

### Added

- Config|Add: docs/ directory scaffolding with ADR and runbook templates
- Config|Add: backfill 17 ADRs documenting load-bearing homelab decisions
- Config|Add: adopter's getting-started guide covering fork-to-deploy steps (#45)
- Services|Add: included uptime kuma for monitoring uptime of certain services

### Changed

- Config|Update: regenerate CHANGELOG for 2026.04.1
- Config|Update: bump yamllint line-length to 160
- Config|Update: link docs/ from top-level README
- Config|Update: drop peer-repo references from ADRs
- Config|Update: drop Rook/Ceph from ADR 0003 and document ADR requirement in CLAUDE.md
- Config|Update: trigger doco-cd redeploy after tandoor pg16 rollback

### Fixed

- Config|Fix: correct ADR evidence citations and cross-reference
- Config|Fix: block legacy Ubuntu-date tags for linuxserver qbittorrent
- Config|Fix: restrict DocoCD deploys to main-branch pushes only (#44)
- Services|Fix: roll back tandoor_postgres to 16.13 after failed pg18 migration (#47)
- Services|Fix: include missing traefik label to uptime-kuma docker compose service

## [2026.04.1] - 2026-04-18

### Changed

- Config|Update: regenerate CHANGELOG for 2026.04.0

### Fixed

- Config|Fix: invoke Release workflow via workflow_call from auto-tag

## [2026.04.0] - 2026-04-18

### Added

- Tests/Terraform|Add: test ansible configuration management with terraform provisioned resources
- Passlib/Package|Add: included passlib package so that Ansible can handle passwords
- Playbook/Run|Add: updated playbook with standard host name of home server, and included missing roles
- Task/Terraform|Add: added task to install terraform globally
- Task/Poetry|Add: added task to install and configure poetry
- Ansible/Local|Add: added option to run ansible playbooks locally using the github repo together with the ansible-pull command
- Docs/Ansible-Pull|Add: further instructions on how to use ansible-pull
- AnsibleGalaxy|Add: installed ansible pip role
- Roles/Projects|Add: created custom role to git clone project repo's with ansible
- GitIgnore|Add: ignore terraform lock file
- Role/Services|Add: initial setup for Services role
- Playbooks|Add: moved playbooks to separate folder and added the `laptop` playbook
- Lint|Add: added a lint configuration file for Ansible
- Development/Role|Add: added tasks to autocomplete terraform commands, and to install npm, nodejs and aws-cli packages
- Gui/Solaar/Surfshark|Add: added more packages for GUI role
- Projects/Git|Add: added additional ansible configuration for git global settings
- System/oh-my-posh|Add: added theming configuration for oh-my-posh
- Lint/Ignore|Add: ignore ansible lint warning
- System/tmux|Add: added installation and configuration for tmux
- Services/Docker|Add: included all docker compose files for home server services
- Services/DockerCompose/Network|Add: created a default docker network for all services
- VScode/Settings|Add: don't consider docker compose files as ansible files
- Readme|Add: included requirements section
- Restic/Role|Add: included ansible galaxy restic role
- ResticProfile/Config|Add: included the resticprofile configuration file for managing all the backups
- GItignore|Add: ignore env files
- Roles/Restore|Add: initial setup of the Restore role
- Services/Tools|Add: included Stirling PDF as tooling for manipulating PDF files
- Services/Tailscale|Add: included a tailscale container sidecar for routing nginx
- Tests/Molecule|Add: included the molecule package for testing ansible roles and playbooks
- Tests/Molecule|Add: included molecule test scenarios for all ansible roles
- Docs/Testing|Add: included some explanations on how to use molecule for testing purposes
- VSCode/Settings|Add: consider all molecule yaml files as ansible files
- Services/Bazarr|Add: added bazarr service for automatic subtitle download
- Services/Linkwarden|Add: added linkwarden service for saving relevant weblinks
- Backup/Config|Add: exclude cache, venv, and log folders from being backed up
- Services/Healthchecks|Add: added healthchecks for almost all docker services
- Ansible/Tailscale|Add: created ansible tasks for installing and configuring Tailscale
- Services/Olivetin|Add: included a healthcheck
- Services/Tools|Add: included it-tools service
- Services|Add: included service "cup"for checking new docker image releases for services stack
- Services/Pinchflat|Add: included Pinchflat service to download youtube videos automatically
- Services|Add: included Grist app for spreadsheet (excel) functionality
- Services/Tools|Add: included Home Assistant service
- Services/Personal|Add: included personal apps for docker deployment
- Services/AI|Add: included Open WebUI service, with Tailscale sidecar
- Services/HomeAssistant|Add: created a separate file specifically for home assistant and its add-ons
- Services/Tools|Add: included ntfy as notification tool
- Services/MoneyMetrics|Add: created a separate docker compose file for Money Metrics services
- Services/Dozzle|Add: included new service Dozzle, to easily check docker logs
- Services/Mealie|Add: included new service Mealie, for managing recipes
- Services/Healthchecks|Add: included missing healthchecks
- Services/Tools|Add: included portracker as service to monitor active ports on the server
- Services/Tools|Add: included a service to convert images
- Services/Tools|Add: included a tool to create automated workflows
- Services/Tools|Add: service to fill and sign PDF documents
- Services/Tools|Add: included a healthcheck for N8N container
- Services/Media|Add: included navidrome, to handle audio clips for morning routines
- Services/Tools|Add: included ConvertX as tool for converting multiple files to different file formats
- Services|Add: updated services
- Services|Add: allow home assistant to access USB devices from the server
- Services|Add: included ironmount for server backups using restic backend
- Services|Add: allow webhooks with N8N
- Services|Add: included healthcheck for Navidrome
- Services|Add: included a postgres database for N8N
- Services|Add: always run ironmount, even after server restart
- Services|Add: included rclone to be used by Ironmount for multibackup options
- Services|Add: included Tandoor as the main recipe service
- Services|Add: included a Romm as game management application
- Services|Add: included a samba container for doorbell video recordings
- Services|Add: included portracker back again
- Services|Add: added termix for remotely ssh'ing to servers
- Services|Add: added Adguardhome for DNS filtering
- Services|Add: added Changedetection for monitoring price changes of retail products
- Services|Add: included healthcheck to Tandoor container. Also, always restart the container unless stopped
- Services|Add: included karakeep for quickly saving links, and automatically categorizing them with AI
- Services|Add: added pocket id for OIDC authentication using passkeys
- Services|Add: included a dashboard to manage services through Tailscale DNS
- Services|Add: replaced transmission openvpn for gluetun + qbittorrent
- Services|Add: included flaresolverr for solving Cloudflare captcha on certain indexers
- Services|Add: included the sabnzbd download client
- Services|Add: included an MQTT service for home assistant. This is useful for the HASS.Agent
- Services|Add: use Pangolin connector to create a tunnel for connecting externally to services
- Services|Add: added Norish as meal planner
- Service|Add: included a service to automatically update DNS mapping in Cloudflare
- Services|Add: included databasus for backing up databases
- Services|Add: OpenCloud setup
- Services|Add: included transmission again as a secondary torrent app
- Services|Add: included Cloudflare tunnel connector for remote access of services
- Services|Add: included audiobookshelf for audiobooks and podcasts
- Services|Add: included Go Access for network traffic monitoring
- Services|Add: included frigate as NVR
- Services|Add: replaced Dozzle for Dockhand
- Services|Add: included dash for system monitoring as integration inside Homarr
- Services|Add: included booklore for book management
- Config|Add: included CLAUDE.md with project conventions and commands
- Services|Add: included homepage dashboard service
- Services|Add: included openthread border router and matter server in home assistant stack
- Config|Add: added GitHub Actions CI pipeline for Ansible linting and Molecule testing
- Config|Add: added Claude Code project settings
- Services|Add: added healthchecks to all services missing them
- Molecule|Add: added prepare playbooks for projects and restore scenarios
- Services|Add: added Docker network creation and automated Compose stack startup
- Config|Add: added interactive new server bootstrap script
- Infrastructure|Add: GitHub Actions workflow for Ansible deployment via Tailscale
- Config|Add: design spec for setup-ansible-deps composite action
- Config|Add: implementation plan for setup-ansible-deps extraction
- Infrastructure|Add: create setup-ansible-deps composite action
- Ansible|Add: included linuxbrew installation and brew packages
- Config|Add: added Traefik migration design spec
- Services|Add: added traefik file provider route for home assistant
- Config|Add: added traefik migration design spec and implementation plan
- Services|Add: included PaperClip AI for agent orchestration
- Services|Add: included dockcheck CLI tool for container status overview
- Ansible|Add: included tree in linuxbrew packages
- Services|Add: re-added n8n workflow automation to ai stack
- Services|Add: updated proxmox configuration with routing and load balancing details
- Services|Add: introduced rustfs service with S3 API and console support
- Config|Add: introduced pre-commit hooks for code quality enforcement
- Config|Add: introduced vault-to-env sync script for local .env restoration
- CD|Add: included doco CD deploy settings file
- Infrastructure|Add: DocoCD stack + SOPS age secrets bootstrap (Phase 0)
- Infrastructure|Add: standalone dockcheck.sh for DocoCD-managed stacks
- Config|Add: DocoCD deploy notifications via Apprise/ntfy
- Config|Add: hide tool-generated cache folders from VSCode Explorer
- Config|Add: Renovate bot configuration for Docker Compose image updates
- Config|Add: CI, Renovate, and activity badges to README
- Config|Add: CalVer tagging with git-cliff CHANGELOG generation
- Config|Add: monthly auto-tag workflow for CalVer releases

### Changed

- Terraform/Files|Refactor: moved files to separate folder
- Terraform/SSH|Refactor: use local ssh key in place of creating one
- Terraform/Tests|Updated terraform code to facilitate the creation of a test environment
- AnsibleGalaxy/Roles|Update: use only docker_ce and poetry roles
- Role/GUI|Update: finished updating & validating the new GUI role
- Role/System|Update: finished updating the new System role
- Vars|Refactor: reuse vars across multiple custom roles
- Inventory|Refactor: standardize file with host data, and commit the standard one
- Docs|Update: updated documentation with new way of running ansible playbooks with vault password file
- System/oh-my-posh|Refactor: placed oh-my-posh code into separate task file
- System/Packages|Refactor: explicitely list packages to install, in place of using a variable
- Vars|Refactor: removed unnecessary shell variable
- Roles/Dependencies|Refactor: made the dependencies between local roles more explicit
- Services/Monitoring|Refactor: included a new monitoring solution (Beszel) in place of the Grafana & Prometheus & Node-Exporter & Cadvisor solution
- Services/Homarr|Update: updated homarr service to 1.6.0
- Services/Ports|Refactor: removed all the exposed ports, since nginx reverse proxy is the main entry point for all the services
- Tests/Docker|Refactor: removed AWS infrastructure setup to enable ansible playbook testing with local docker containers since they are cheaper, faster, and less overhead to manage
- Backup/ResticProfile|Refactor: use Cloudflare R2 in place of Backblaze B2, because of increased free bandwith
- Readme/Secrets|Refactor: removed secrets from readme file
- Docker/Secrets|Refactor: get secrets from .env file
- Role/Restore/Secrets|Refactor: create the password file in the same directory as where the original restic profile config file is
- Role/Restore|Refactor: made username and bucket url into environment variables
- Role/Services|Refactor: use the env variables for pulling and starting docker compose services
- Docker/Envs|Refactor: made the username into an environment variable
- Variables/Username|Refactor: standardized usage of the `username` variable
- Readme/Docs|Update: updated the readme with up-to-date setup for the repo
- Roles/Projects|Refactor: moved money-metrics repo from Gitlab to Github
- Services/Versions|Update: updated versions of multiple services
- Services|Update: updated images versions
- Services|Refactor: removed unused stack
- Ansible/Role/Projects|Refactor: removed gitlab related tasks, since last gitlab repo was migrated to github
- Services|Update: updated multiple images
- Services/Database|Refactor: updated names of money metrics container services
- Services/IFO|Refactor: updated docker file referring to personal project Financial Organizer
- Services|Update: updated main docker compose file with links to personal projects docker compose files
- Services/Homarr|Update: updated homarr dashboard service to 1.25
- Services/MoneyMetrics|Refactor: use env variables to get required mongodb credentials
- Services|Refactor: modified configuration of services files in a more standardized format
- Services/Tools|Update: updated portracker to newer version
- Services/Tools|Refactor: included some environment variables to improve user experience of ConvertX service
- Services|Refactor: keep main services running, even after a server restart
- Services|Refactor: deleted unused services
- Services|Refactor: changed filebrowser to filebrowser quantum
- Services|Refactor: use OIDC with Pocket-ID on services that support it
- Services|Refactor: removed autodetect feature from Home Assistant by not exposing it anymore
- Services|Refactor: replaced stirling-pdf for bentopdf, since it's more modern and lightweight
- Services|Refactor: updated media services to use new folder structure for downloaded media
- Services|Refactor: make all the Arr stack services use the gluetun network, for VPN privacy
- Services|Refactor: use new disk for storing media
- Services|Update: updated glance
- Services|Update: updated Beszel agent to latest version
- Services|Refactor: moved networking related docker containers to separate folder
- Services|Refactor: moved Zerobyte to separate docker compose stack
- Services|Refactor: made Home Assistant capable of automatically discovering devices again on the local network, to access Sonos devices
- Services|Refactor: moved filebrowser container setup to storage stack, and renamed general stack to dashboards
- Services|Refactor: updated the domain name ending used for all services
- Services|Refactor: removed opencloud
- Services|Refactor: removed pangolin connector and cloudflare ddns, since they are not required anymore
- Services|Refactor: allow pulling of latest images for games
- Services|Update: updated multiple services to latest versions
- Services|Refactor: removed transmission as torrent client
- Services|Refactor: migrated jellyseerr to seerr
- Config|Refactor: restructured README with services overview and streamlined instructions
- Services|Update: pinned glance image to v0.8.4
- Services|Refactor: moved dash to dashboards stack
- Services|Update: updated nginx-proxy-manager to 2.14
- Ansible|Update: re-encrypted system role vault variables
- Config|Migrate: migrated package manager from Poetry to uv
- Services|Refactor: manage .env files through Ansible vault with pre-commit sync
- Ansible|Refactor: moved role orchestration to playbook level
- Ansible|Update: split apt cache update and upgrade into separate tasks
- Projects|Update: added zeta repository
- Ansible|Update: restrict Molecule tests to manual workflow triggers
- Ansible|Refactor: migrated restore role to use raw restic and added nextcloud data restore
- Config|Update: migrate to Python 3.14
- Config|Update: bump ansible to v13 (ansible-core 2.20.3) for Python 3.14 compatibility
- Infrastructure|Refactor: extract shared composite action for Ansible workflow setup
- Infrastructure|Refactor: rename CI workflow to Quality Check
- Infrastructure|Refactor: split deploy into separate update and restore workflows
- Ansible|Refactor: use dedicated SSH key path for GitHub access
- Ansible|Update: update vault variables
- Config|Update: enable superpowers plugin in Claude settings
- Ansible|Update: skip Docker installation when already present
- Config|Update: update README and CLAUDE.md to reflect CI-based deployments
- Config|Update: add verbose logging to CI playbook workflows
- Config|Update: enable colored Ansible output for CI logs
- Ansible|Refactor: separate docker compose pull and up into distinct tasks
- Config|Update: enable YAML stdout callback for readable Ansible output
- Config|Update: address spec review feedback for setup-ansible-deps
- Config|Update: document secret management workflow in README
- Infrastructure|Refactor: slim setup-ansible to deployment connectivity only
- Infrastructure|Refactor: use setup-ansible-deps in quality check pipeline
- Infrastructure|Refactor: use setup-ansible-deps in deployment workflows
- Infrastructure|Update: run molecule scenarios in parallel with lint on push and dispatch
- Themes|Update: updated old oh-my-posh theme config
- Ansible|Update: skip SSH key authorization when key already exists
- Themes|Update: changed server oh-my-posh accent color to blue
- Theme|Update: updated the oh-my-posh theme to the original theme used on the server
- Ansible|Refactor: sync docker compose files directly instead of relying on cloned repo
- Services|Refactor: updated path of where services data is stored
- Playbook|Refactor: removed unnecessary configuration of repositories on server
- Ansible|Refactor: removed unused env variables from vault
- Config|Update: corrected outdated information in README and CLAUDE docs
- Ansible|Refactor: simplified failure reporting in compose tasks and removed verbose flag from deploy workflow
- Services|Refactor: replaced adguardhome with dozzle for container log monitoring
- Services|Update: added memory limits to booklore and filebrowser
- Service|Update: grist to latest version
- Services|Update: added memory limit to qbittorrent
- Services|Refactor: replaced nginx proxy manager with traefik
- Services|Update: added traefik labels to dashboard services
- Services|Update: added traefik labels to monitoring services
- Services|Update: added traefik labels to media services
- Services|Update: added traefik labels to immich
- Services|Update: added traefik labels to frigate
- Services|Update: added traefik labels to storage services
- Services|Update: added traefik labels to tool services
- Services|Update: added traefik labels to backup services
- Services|Update: added traefik labels to romm
- Ansible|Update: added traefik env vars to vault
- Services|Update: updated homeassistant router rule to use correct host
- Infrastructure|Update: bumped GitHub Actions to Node.js 24-compatible versions
- Services|Update: pinned all Docker images to specific version tags
- Services|Migrate: replaced Booklore with Grimmory for book management
- Services|Update: renamed Cloudflare API token env var for Traefik
- Services|Refactor: migrated Traefik to file-based config with local domain and pihole DNS sync
- Services|Migrate: updated all services to local.dynabase.nl domain and https entrypoint
- Ansible|Update: re-encrypted vault with new networking variables
- Services|Refactor: moved PIHOLE_URL to env vars and updated traefik config
- Services|Update: bumped grist to 1.7.12
- Roles|Refactor: updated ip address of home server in variables
- Services|Refactor: added Traefik reverse proxy and vault-managed credentials to rustfs
- Config|Update: disabled automatic Python venv activation in VS Code terminal
- Config|Update: replaced sensitive data in env_vault.yml with new encrypted values
- Config|Update: added push trigger for main branch in update-home-server workflow
- Services|Update: bumped services to latest patch versions
- Services|Update: bumped services with reviewed minor version changes
- Services|Migrate: bumped zerobyte to v0.34.0 with new APP_SECRET + BASE_URL env vars
- Services|Update: bumped tandoor 2.3.6 -> 2.6.9
- Services|Migrate: immich v2.4.1 -> v2.7.5 with VectorChord DB swap
- Services|Migrate: bentopdf to ghcr.io/alam00000/bentopdf v2.8.2
- Services|Migrate: monitoring/ to DocoCD-managed (Phase 1 pilot)
- Services|Migrate: dashboards/ to DocoCD-managed
- Services|Migrate: tools/ to DocoCD-managed
- Services|Migrate: backups/ to DocoCD-managed
- Services|Migrate: ai/ to DocoCD-managed (per-service enc files due to pg password collision)
- Services|Migrate: storage/ to DocoCD-managed
- Services|Migrate: networking/ to DocoCD-managed (final Phase 2 step)
- Services|Migrate: games/ to DocoCD-managed
- Services|Migrate: photos/ to DocoCD-managed (immich hwaccel config committed)
- Services|Migrate: security/ to DocoCD-managed
- Services|Migrate: home_assistant/ to DocoCD-managed
- Services|Migrate: media/ to DocoCD-managed (final migration)
- Ansible|Refactor: retire Ansible deploy tasks, consolidate gitops bootstrap
- Infrastructure|Refactor: move gitops stack from services/ to bootstrap/
- Ansible|Refactor: renamed services role to docker_host
- Config|Update: retitled README to GitOps Homelab
- Config|Refactor: rename project to gitops-homelab
- Config|Update: ignored .worktrees/ directory
- Config|Refactor: scoped configure-home-server workflow to bootstrap paths
- Config|Refactor: slimmed CLAUDE.md to a thin pointer to README
- Ansible|Refactor: inlined restore role setup.yml into main.yml
- Ansible|Refactor: cleaned up molecule converge boilerplate
- Infrastructure|Update: auto-set DOCKER_HOST when not on the home server
- Infrastructure|Update: batch docker inspect calls in dockcheck.sh
- Infrastructure|Update: parallel-fetch compose files in dockcheck.sh
- Infrastructure|Refactor: simplify dockcheck.sh
- Config|Update: trigger deploy to smoke-test DocoCD ntfy notifications
- Revert "Config|Update: trigger deploy to smoke-test DocoCD ntfy notifications"

### Fixed

- Poetry/Version|Fix: repair incompatilibilties
- Loops|Fix: avoid conflicts due to naming of loop variables
- Vault/Secrets|Fix: place the file with secrets in the correct place inside the role subdirectory
- Tasks|Flow|Fix: small corrections
- Local/AnsibleGalaxy|Fix: install Ansible Galaxy packages before executing roles
- Role/System|Fix: fixed bug where ansible variable couldn't be found
- Playbook/Run|Fix: facts need to be gathered for ansible variables to be used properly
- Linting|Fix: multiple linting corrections
- System/oh-my-posh|Fix: fixed installation of ob-my-posh package
- Ansible/Linting|Fix
- Tmux|Fix: don't try to install tmux again if already on the system
- ResticProfile/Env|Fix: corrected setting of env variables for accessing remote repository
- Role/Services/Checks|Fix: corrected usage of register stat check
- Roles|Fixes: solved multiple small bugs still present in local roles
- Roles/Restore|Fix: don't become sudo when restoring restic backups
- Ansible/Linting|Fix: standardized ansible linting
- Linting|Fix: removed dashes from vault files, since it conflicts with Molecule testing
- Linting|Fix
- Linting|Fix: corrected line spacings
- VSCode/Config|Fix: don't mark yaml files outside of the workspace as Ansible files
- Text|Fix
- Services/Photos|Fix: corrected naming of Immich services, since they are fixed
- Ansible/Vault/Projects|Fix: updated Github access key
- Services|Fix: removed secrets
- Services|Fix: added additional trusted domain to avoid conflicts
- Services|Fix: corrected healthcheck of gluetun
- Services|Fix: added missing restart policies to mosquitto, cloudflare_tunnel, and tandoor
- Services|Fix: moved hardcoded credentials to .env files across all service stacks
- Services|Fix: added missing restart policies to romm and romm_mariadb
- Ansible|Fix: pinned Galaxy role versions in requirements.yml
- Services|Fix: added DNS fallback servers to NPM and fixed cloudflare_tunnel indentation
- Services|Fix: fixed healthchecks for audiobookshelf, beszel, and changedetection
- Ansible|Fix: add default molecule scenario to fix CRITICAL glob error
- Ansible|Fix: resolve all yamllint errors and warnings
- Ansible|Fix: prefix register variables with role name and add missing become
- Ansible|Fix: update ssh_key references to projects_ssh_key in github tasks
- Ansible|Fix: add prepare playbook to generate SSH key for system molecule test
- Ansible|Fix: set changed_when false on restic restore tasks to pass idempotence test
- Ansible|Fix: create .ssh directory before generating SSH keypair in system prepare
- Config|Fix: bump ansible to v12 for Python 3.14 compatibility
- Config|Fix: update uv.lock for ansible 12.x
- Infrastructure|Fix: pin Python interpreter in deploy inventory to suppress warning
- Ansible|Fix: add timeout and error handling to docker compose task
- Services|Fix: correct nginx-proxy-manager image tag to full semver
- Config|Fix: resolve yamllint and ansible-lint warnings
- Config|Fix: resolve molecule galaxy dependency and removed yaml callback plugin
- Ansible|Fix: add projects role to update playbook for repo sync
- Ansible|Fix: use user-level SSH key instead of per-repo deploy keys
- Ansible|Fix: always reauthorize SSH key to prevent molecule/server key conflicts
- Ansible|Fix: corrected restic restore target paths and tolerate xattr errors
- Services|Fix: corrected mount volume for databusus container
- Ansible|Fix: fixed line length violations in compose tasks
- Ansible|Fix: fixed indentation in services env vault
- Services|Fix: set Docker API version for Traefik compatibility
- Services|Fix: corrected Grimmory database env var names to match expected format
- Services|Fix: upgraded Traefik to v3.6.10 for Docker API version auto-negotiation
- Services|Fix: corrected Grimmory env var names for user/group ID and removed unused DISK_TYPE
- Services|Fix: added explicit router-service linking for VPN-routed Traefik services
- Services|Fix: switched paperclip healthcheck from wget to curl
- Ansible|Fix: re-encrypted vault to fix YAML parsing in CI
- Ansible|Fix: corrected vault indentation for photos key and updated homepage domain
- Services|Fix: corrected n8n external domain from dynbase.nl to dynabase.nl
- Services|Fix: updated some settings
- Services|Fix: corrected syntax for proxmox host rule in Traefik configuration
- Config|Fix: preserved existing vault entries when syncing partial .env files
- Config|Fix: added missing trailing newlines to JSON files
- Services|Fix: added explicit Traefik service labels to RustFS for correct multi-port routing
- Services|Fix: pinned paperclip and rustfs to prevent :latest drift
- Config|Fix: added missing trailing newline to .doco-cd.yml
- Services|Fix: corrected invalid image tags from earlier bumps
- Ansible|Fix: install sops from upstream .deb (not in Ubuntu apt)
- Ansible|Fix: install sops via Linuxbrew instead of upstream .deb
- Services|Fix: drop custom healthcheck from doco-cd compose
- Config|Fix: scope .doco-cd.yml to gitops only (disable auto_discover)
- Config|Fix: remove gitops from .doco-cd.yml (self-deploy recursion)
- Services|Fix: pass SOPS_AGE_KEY to doco-cd via env, not _FILE mount
- Services|Fix: put final env-var names in secrets.enc.env (drop ${} indirection)
- Services|Fix: cloudflare_tunnel uses --token-file (TUNNEL_TOKEN env rejected)
- Ansible|Fix: tunnel_token mode 0644 so distroless cloudflared uid 65532 can read it
- Infrastructure|Fix: point restore role and zerobyte at ~/services_data
- Services|Fix: set ALLOWED_HOSTS/CSRF_TRUSTED_ORIGINS for tandoor 2.6.9
- Config|Fix: updated roles/ comment in README after docker_host rename
- Config|Fix: add sidecar Apprise API container so DocoCD can notify
- Config|Fix: trigger Configure Home Server workflow on bootstrap/** changes
- Ansible|Fix: persisted projects test SSH key across molecule runs
- Ansible|Fix: switched projects molecule test to vault-encrypted SSH key

### Removed

- GroupVars|Remove: deleted group vars folder, since it's not really that useful for now
- Tailscale|Remove: remove placeholder configuration for installing tailscale, since other solution (docker-based) will be used
- Tests/Terraform|Remove: deleted the test setup using terraform, since it's way more overhead than using a standard ansible testing solution like Molecule
- Services/Tailscale|Remove: removed tailscale docker sidecar for nginx, since it doesn't work properly
- Services/Pinchflat|Remove: deleted service since a better solution `Freetube` was found
- Services|Remove: removed Bazarr, since it doesn't work properly to get subtitles for movies
- Services/HomeAssistant|Remove: removed home assistant services related to voice assistant
- Services/NTFY|Remove: removed ntfy service, since it is not being used
- Services/Tools|Remove: deleted linkwarden, due to low usage
- Services|Remove: deleted Mealie, since it is not being used anymore
- Services|Remove: deleted Pocket-ID service and all related OIDC configuration of self hosted services. The authentication solution is not ideal when dealing with multiple DNS for single services (local & tailscale)
- Services|Remove: deleted Norish
- Services|Remove: removed Go Access from networking stack
- Services|Remove: removed flaresolverr from media stack
- Services|Remove: removed termix from monitoring stack
- Services|Remove: removed n8n, karakeep, and dash from tools stack
- Ansible|Remove: removed development and gui roles, laptop playbook, and unused galaxy dependencies
- Ansible|Remove: removed unused laptop and wsl oh-my-posh themes
- Ansible|Remove: deleted backup/ folder and updated references
- Ansible|Remove: deleted unused local.yml playbook
- Ansible|Remove: remove Tailscale setup and SSH key copy from system role
- Infrastructure|Remove: remove local deployment files superseded by CI workflows
- Cleanup|Remove: deleted superpowers skill docs
- Services|Remove: removed dockhand from tools stack
- Services|Remove: deleted adguardhome, since it appears to interfere with network stability
- Services|Remove: deleted Traefik migration design and implementation plan documents
- Config|Remove: removed sync-env-to-vault pre-commit hook
- Config|Remove: deleted docker compose tasks from Ansible playbook
- Config|Remove: deleted compose.yml from docker services setup tasks
- Config|Remove: delete .doco-cd.yml until Phase 1 migration
- Config|Remove: dropped historical env/vault sync scripts
- Ansible|Remove: removed placeholder molecule/default scenario


