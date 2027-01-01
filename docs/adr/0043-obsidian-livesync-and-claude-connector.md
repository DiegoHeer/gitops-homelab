# 0043 — Obsidian notes sync through CouchDB, shared with a Claude connector

- **Status**: Accepted
- **Date**: 2027-01-01
- **Deciders**: Diego

## Context

The Obsidian vault synced between laptop and phone with the Remotely Save plugin and a RustFS bucket.
It syncs only on a timer while Obsidian is open, and RustFS stores objects in its own on-disk format, so
no MCP server can read the notes. The Claude phone app must be able to read and edit notes, without a new
subscription. LiveSync was used before and removed in April 2026 because its manual setup was cumbersome;
it now has a Setup URI that carries all settings.

## Decision

Run **CouchDB** as the sync hub for the **Self-hosted LiveSync** plugin, and **obsidian-sync-mcp** on the same
database as the Claude connector. Both live in a separate `notes` stack. CouchDB is reachable only on
`livesync.local.dynabase.nl`; only the connector is public.

## Consequences

- `+` near-live two-way sync, and edits by Claude reach every device the same way
- `+` notes are end-to-end encrypted in CouchDB; its data is covered by the existing `services_data` backup
- `+` a separate stack keeps Nextcloud and RustFS credentials out of the public connector's environment,
  and a failed notes deploy cannot roll back storage services
- `−` the connector holds the encryption passphrase, so the home server can still decrypt the notes
- `−` the connector has one password and its own login page; it does not use Pocket ID
- `−` when Claude and a device edit the same note at the same time, the last write wins
- `−` away from home, devices sync only with Tailscale on (ADR 0041)
- `−` a restore needs both the CouchDB data and `COUCHDB_PASSPHRASE` from SOPS
- `−` obsidian-sync-mcp is a small project; replacing it does not affect the sync itself

## Rejected alternatives

- **Remotely Save plus a copy job from RustFS to a folder**: two sync steps, slower, weaker conflict handling.
- **Obsidian Sync with Vault Cortex**: needs a subscription.
- **Syncthing**: no official iPhone app.

## Evidence

- `services/notes/` — the stack
- Commit 40f4781 — the earlier LiveSync removal
