<?php

// Trips worth a route, soonest first: timed events at a place that is not a regular one, from 18:00 the evening before.
return static function (array $ical, DateTimeImmutable $now): array {
    $tz = new DateTimeZone('Europe/Amsterdam');
    $regularFrom = 3;
    $now = $now->setTimezone($tz);

    // Google writes "Name, Street 42, 1234 AB Town, Country"; some calendars use line breaks or no comma.
    $parseAddress = static function (string $location): array {
        $parts = array_map('trim', preg_split('/[,\n]/', $location));
        foreach ($parts as $index => $part) {
            if (! preg_match('/^(.*?)\b([1-9]\d{3})\s?([A-Z]{2})\b\s*(.*)$/', $part, $match)) {
                continue;
            }
            $street = trim($match[1]) !== '' ? trim($match[1]) : ($parts[$index - 1] ?? '');
            preg_match_all('/(?<![-\d])\d+(?:\s?[a-zA-Z])?\b/', $street, $numbers);

            return [
                'place' => implode(' · ', array_filter([trim($match[4]), $street])),
                'postcode' => $match[2].$match[3],
                'number' => $numbers[0] === [] ? null : strtoupper(str_replace(' ', '', end($numbers[0]))),
            ];
        }

        return ['place' => $parts[0], 'postcode' => null, 'number' => null];
    };

    $events = [];
    foreach ($ical['ical'] ?? [] as $event) {
        $location = trim((string) ($event['LOCATION'] ?? ''));
        if ($location === '' || str_contains($location, '://') || ($event['all_day'] ?? false)) {
            continue;
        }
        try {
            $start = (new DateTimeImmutable($event['DTSTART'] ?? 'missing'))->setTimezone($tz);
        } catch (Exception) {
            continue;
        }
        $parsed = $parseAddress($location);
        $events[] = [
            'title' => (string) ($event['SUMMARY'] ?? 'Untitled'),
            'location' => $location,
            ...$parsed,
            'start' => $start,
            'key' => $parsed['postcode'] !== null
                ? $parsed['postcode'].' '.$parsed['number']
                : mb_strtolower(preg_replace('/\s+/', ' ', $location)),
        ];
    }

    $visits = array_count_values(array_column($events, 'key'));
    $isTrip = static fn (array $event): bool => $visits[$event['key']] < $regularFrom
        && $event['start'] > $now
        && $now >= $event['start']->modify('-1 day')->setTime(18, 0);
    $trips = array_filter($events, $isTrip);
    usort($trips, static fn (array $a, array $b): int => $a['start'] <=> $b['start']);

    return array_map(static fn (array $trip): array => array_diff_key($trip, ['key' => 1]), $trips);
};
