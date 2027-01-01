<?php

// Finds the first trip with a Dutch address and its travel rows. $get(url, query) returns decoded JSON, or null on failure.
// Returns null when there is no trip; empty rows when there is one but no route was found.
return static function (array $trips, string $from, DateTimeImmutable $now, callable $options, callable $get): ?array {
    $utc = static fn (DateTimeImmutable $time): string => $time->setTimezone(new DateTimeZone('UTC'))->format('Y-m-d\TH:i:s\Z');

    // "lat,lon"; null when the lookup failed; false when the place is not in the Netherlands.
    $locate = static function (array $trip) use ($get): string|false|null {
        if ($trip['postcode'] !== null) {
            $found = $get('https://api.pdok.nl/bzk/locatieserver/search/v3_1/free', [
                'q' => trim("{$trip['postcode']} {$trip['number']}"), 'fq' => 'type:adres', 'rows' => 1, 'fl' => 'centroide_ll',
            ]);
            $point = $found['response']['docs'][0]['centroide_ll'] ?? '';

            return preg_match('/POINT\(([\d.]+) ([\d.]+)\)/', $point, $match) ? "{$match[2]},{$match[1]}" : null;
        }
        $found = $get('https://api.transitous.org/api/v1/geocode', ['text' => $trip['location']]);
        if ($found === null) {
            return null;
        }

        return ($found[0]['country'] ?? null) === 'NL' ? "{$found[0]['lat']},{$found[0]['lon']}" : false;
    };

    $planRoutes = static function (array $trip, string $to) use ($from, $now, $options, $get, $utc): array {
        $plan = static fn (array $query): array => $get('https://api.transitous.org/api/v5/plan', $query + [
            'fromPlace' => $from, 'toPlace' => $to, 'numItineraries' => 5,
            'postTransitModes' => 'WALK', 'maxPreTransitTime' => 1800, 'maxPostTransitTime' => 2400,
        ]) ?? [];
        $arriveBy = ['time' => $utc($trip['start']), 'arriveBy' => 'true'];
        $byBike = ['preTransitModes' => 'BIKE', 'directModes' => 'BIKE'];

        $bike = $plan($arriveBy + $byBike);
        $noBike = $plan($arriveBy + ['preTransitModes' => 'WALK', 'directModes' => 'WALK']);

        $departures = array_map(static fn (array $itinerary): DateTimeImmutable => new DateTimeImmutable($itinerary['startTime']), $bike['itineraries'] ?? []);
        $afterLastOnTime = $departures === [] ? $trip['start']->modify('-3 hours') : max($departures)->modify('+1 minute');
        $late = $plan(['time' => $utc(max($afterLastOnTime, $now)), 'arriveBy' => 'false'] + $byBike);

        return $options(['bike' => $bike, 'noBike' => $noBike, 'late' => $late], $trip['start'], $now);
    };

    foreach ($trips as $trip) {
        try {
            $to = $locate($trip);
            if ($to !== false) {
                return ['trip' => $trip, 'rows' => $to === null ? [] : $planRoutes($trip, $to)];
            }
        } catch (Throwable) {
            return ['trip' => $trip, 'rows' => []];
        }
    }

    return null;
};
