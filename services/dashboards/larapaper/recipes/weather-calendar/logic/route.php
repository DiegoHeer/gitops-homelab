<?php

// First trip with a Dutch address, plus its travel rows; null means no trip, empty rows mean no route found.
return static function (array $trips, string $from, DateTimeImmutable $now, callable $options, callable $get): ?array {
    $utc = static fn (DateTimeImmutable $time): string => $time->setTimezone(new DateTimeZone('UTC'))->format('Y-m-d\TH:i:s\Z');

    // "lat,lon"; null when the lookup failed; false when it is no Dutch place. Both services guess, so check their answer.
    $locate = static function (array $trip) use ($get): string|false|null {
        if ($trip['postcode'] !== null) {
            $found = $get('https://api.pdok.nl/bzk/locatieserver/search/v3_1/free', [
                'q' => trim("{$trip['postcode']} {$trip['number']}"), 'fq' => 'type:adres', 'rows' => 1, 'fl' => 'postcode,centroide_ll',
            ]);
            $address = $found['response']['docs'][0] ?? [];
            $isRightPlace = ($address['postcode'] ?? null) === $trip['postcode'];

            return $isRightPlace && preg_match('/POINT\(([\d.]+) ([\d.]+)\)/', $address['centroide_ll'] ?? '', $match) ? "{$match[2]},{$match[1]}" : null;
        }
        $found = $get('https://api.transitous.org/api/v1/geocode', ['text' => $trip['location']]);
        if ($found === null) {
            return null;
        }

        $name = mb_strtolower($found[0]['name'] ?? '');
        $wanted = mb_strtolower(trim(explode(',', $trip['location'])[0]));
        $isSameName = $name !== '' && (str_starts_with($name, $wanted) || str_starts_with($wanted, $name));

        return $isSameName && $found[0]['country'] === 'NL' ? "{$found[0]['lat']},{$found[0]['lon']}" : false;
    };

    $planRoutes = static function (array $trip, string $to) use ($from, $now, $options, $get, $utc): array {
        $plan = static fn (array $query): ?array => $get('https://api.transitous.org/api/v5/plan', $query + [
            'fromPlace' => $from, 'toPlace' => $to, 'numItineraries' => 5,
            'postTransitModes' => 'WALK', 'maxPreTransitTime' => 1800, 'maxPostTransitTime' => 2400,
        ]);
        $arriveBy = ['time' => $utc($trip['start']), 'arriveBy' => 'true'];
        $byBike = ['preTransitModes' => 'BIKE', 'directModes' => 'BIKE'];

        $bike = $plan($arriveBy + $byBike);
        if ($bike === null) {
            return []; // Do not let the device wait for two more timeouts.
        }
        $noBike = $plan($arriveBy + ['preTransitModes' => 'WALK', 'directModes' => 'WALK']) ?? [];

        $departures = array_map(static fn (array $itinerary): DateTimeImmutable => new DateTimeImmutable($itinerary['startTime']), [...$bike['direct'] ?? [], ...$bike['itineraries'] ?? []]);
        $afterLastOnTime = $departures === [] ? $trip['start']->modify('-3 hours') : max($departures)->modify('+1 minute');
        $late = $plan(['time' => $utc(max($afterLastOnTime, $now)), 'arriveBy' => 'false'] + $byBike) ?? [];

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
