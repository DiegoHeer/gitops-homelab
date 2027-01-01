# 0044 — TRMNL trip screen as a second recipe that skips itself

- **Status**: Accepted
- **Date**: 2027-01-01
- **Deciders**: Diego

## Context

The TRMNL should show travel options for calendar events at unusual places, but
only on a button click; the normal screen (ADR 0039) must stay the default.
LaraPaper moves to the next playlist item at every device call and cannot tell a
click from the device's own 15-minute call. Patching LaraPaper to detect clicks
would break on updates; letting the screens take turns was rejected by Diego.

Routes need bike + train + tram + bus in one trip. Google Routes needs a payment
card and has no single bike + transit route.

## Decision

Add a second recipe, "Trip", after the normal one in the playlist. It sets
LaraPaper's `TRMNL_SKIP_DISPLAY` when there is no trip, or when the normal screen
was shown 13 minutes ago or more: such a call is the device's timer, not a click.

Routes come from Transitous (free, no key, open-source projects only, hence the
MIT licence). Dutch addresses with a postcode are looked up at PDOK, the
government address register, because Transitous' own lookup often returns only
the street, or the same street in another town. The starting point is rounded to
about 100 m and kept in the recipes' SOPS file.

## Consequences

- `+` No change to LaraPaper and no new service.
- `+` The logic stays in tested PHP closures; both screens share it.
- `−` A click in the last 2 minutes before a timer call refreshes the normal
  screen instead; click again.
- `−` A device retry soon after a failed download looks like a click, so the trip
  screen can show without one. The next call brings the normal screen back.
- `−` Changing the 15-minute refresh interval means changing the 13 minutes too.
- `−` The start point and event addresses go to Transitous; postcode and house
  number go to PDOK.
- `−` Transitous is run by volunteers without guarantees. When it is down the
  normal screen says "No route found" and the rest keeps working.

## Evidence

- `services/dashboards/larapaper/recipes/weather-calendar/` (`trip.blade.php`, `logic/skip.php`, `logic/route.php`)
- https://transitous.org/api/ (usage policy)
