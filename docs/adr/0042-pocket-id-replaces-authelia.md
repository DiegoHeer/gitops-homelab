# 0042 — Pocket ID replaces Authelia as the OIDC provider

- **Status**: Accepted
- **Date**: 2026-12-24
- **Deciders**: Diego

## Context

ADR 0018 chose Authelia over Pocket ID mainly because Authelia keeps users,
groups and clients in committed YAML. This repo is public, so
`users_database.yml` publishes every user's email, display name, groups and
password hash, and adding a user means a public commit. Authelia also has no
`end_session_endpoint`, so Grist, Outline and DeckView carry logout
workarounds. No service uses Authelia's forward-auth; all five consumers use
native OIDC. Pocket ID v3 now has a built-in admin MCP server
(`/api/admin/mcp`) for managing users, groups, clients and login codes.

## Decision

Run **Pocket ID v3** at `pocketid.dynabase.nl` as the single OIDC provider and
retire Authelia. Users, groups and OIDC clients live in Pocket ID's database
and are managed through its UI or MCP server, not in git. The container,
its routing and the `ENCRYPTION_KEY` (SOPS) stay in git.

## Consequences

- `+` no user data in the public repo; adding a user is no longer a commit
- `+` RP-initiated logout (`end_session_endpoint`); the logout workarounds go
- `+` user and client admin by UI or MCP, including one-time login codes
- `+` passkey-only by design, which matches how Authelia was already used
- `−` reverses part of ADR 0018: users, groups **and** clients leave git;
  the data folder plus `ENCRYPTION_KEY` become the only source of truth
- `−` a restore needs both the Zerobyte backup of
  `/home/diego/services_data/security/pocket_id/` and the same `ENCRYPTION_KEY`
- `−` every user gets a new `sub`; each app must link the existing account
  (by email or a one-off DB fix) to avoid duplicates
- `−` every user enrols a new passkey
- `−` no forward-auth; an app without its own OIDC would need a separate proxy

## Rejected alternatives

- **Authelia + LLDAP** (users in an LDAP server with a web UI): users leave
  git but clients stay, logout stays broken, and it adds a container without
  an MCP server.
- **Pocket ID clients via its Terraform provider**: keeps clients in git but
  adds a new tool and state file outside the DocoCD flow, for five clients.

## Evidence

- `services/security/docker-compose.yaml` — `pocket_id` service
- PR #344 — Pocket ID next to Authelia, `ENCRYPTION_KEY`, admin MCP in `.mcp.json`
- PR #345 — Linkding and RustFS console moved to Pocket ID
- PR #348 — Grist, Outline and DeckView moved to Pocket ID; logout workarounds removed
- Authelia service, config and secrets removed in the PR that accepted this ADR
