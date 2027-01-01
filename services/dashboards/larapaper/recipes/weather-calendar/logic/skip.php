<?php

// A call soon after the normal screen was shown is a click; the device's own call comes after 15 minutes, its prerender after 13.
return static fn (?DateTimeImmutable $normalShownAt, DateTimeImmutable $now, bool $hasRows): bool => ! $hasRows
    || $normalShownAt === null
    || $now->getTimestamp() - $normalShownAt->getTimestamp() >= 13 * 60;
