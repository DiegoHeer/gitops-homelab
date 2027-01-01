<?php

// LaraPaper cannot tell a button click from the device's own 15-minute call. A call soon after the normal
// screen was shown must be a click. 13 minutes leaves room for LaraPaper's prerender, 1-2 minutes ahead of the call.
return static fn (?DateTimeImmutable $normalShownAt, DateTimeImmutable $now, bool $hasRows): bool => ! $hasRows
    || $normalShownAt === null
    || $now->getTimestamp() - $normalShownAt->getTimestamp() >= 13 * 60;
