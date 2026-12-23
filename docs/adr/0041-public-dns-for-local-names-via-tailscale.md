# 0041 — Public DNS points `*.local` at the server's Tailscale IP

- **Status**: Accepted
- **Date**: 2026-12-23
- **Deciders**: Diego

## Context

Away from home, tailnet clients reached `*.local.dynabase.nl` through a Tailscale split-DNS rule
(`local.dynabase.nl → 192.168.1.11`, Pi-hole) and the server's `192.168.1.0/24` subnet route.
Pi-hole answers with the LAN IP `192.168.1.10`. On a guest network that also uses `192.168.1.0/24`
(Starlink, many consumer routers), the client sends that traffic to its local LAN instead of the tailnet,
and the service is unreachable. Rejected: renumbering the home LAN (touches the router, DHCP reservations,
Pi-hole and hard-coded IPs across the repo) and a tailnet-only DNS container (one more service to run).

## Decision

A DNS-only Cloudflare record `*.local.dynabase.nl A 100.94.142.35` (the home server's Tailscale IP)
replaces the Tailscale split-DNS rule. On the LAN, Pi-hole still answers first with `192.168.1.10`.

## Consequences

- `+` `*.local` services work from any network while Tailscale is on, whatever its subnet
- `+` no new container; Traefik already listens on all interfaces, including `tailscale0`
- `+` if Pi-hole is down, a tailnet client still resolves `*.local` through public DNS
- `−` the server's Tailscale IP is public; it is reachable only from inside the tailnet
- `−` the record is managed by hand in Cloudflare (herald skips `*.local`), and must change if the server's Tailscale IP does
- `−` away from home, other LAN devices are reachable only through Traefik routes, not by hostname
- `−` a network whose resolver blocks private/CGNAT answers (DNS-rebind protection) gets no answer

## Evidence

- Cloudflare zone `dynabase.nl`: record `*.local.dynabase.nl` (id `c6333c025df3cd90d6c2518ac6b52cb0`)
- Tailscale admin console → DNS: split-DNS nameserver `192.168.1.11` for `local.dynabase.nl` removed
- `services/networking/docker-compose.yaml` — Traefik publishes `80`/`443` on all interfaces
