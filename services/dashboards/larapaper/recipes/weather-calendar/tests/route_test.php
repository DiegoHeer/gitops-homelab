<?php

$route = logic('route');
$plans = require __DIR__.'/../fixtures/plans.php';
$now = amsterdam('2027-01-04 19:00');
$from = '52.0697,4.3225';
$depot = ['title' => 'Pickup', 'location' => 'Depot, De Hoogt 42, 5175 AX Loon op Zand', 'place' => 'x', 'postcode' => '5175AX', 'number' => '42', 'start' => amsterdam('2027-01-05 09:00')];
$station = ['location' => 'Utrecht Centraal', 'postcode' => null, 'number' => null] + $depot;
$pdok = ['response' => ['docs' => [['centroide_ll' => 'POINT(5.06349035 51.62851394)']]]];

// Answers by URL part; records every request.
$fake = static function (array $answers, array &$calls): Closure {
    return static function (string $url, array $query) use ($answers, &$calls): ?array {
        $calls[] = ['url' => $url] + $query;
        foreach ($answers as $part => $answer) {
            if (str_contains($url, $part)) {
                return is_callable($answer) ? $answer($query) : $answer;
            }
        }

        return null;
    };
};
$planner = static fn (array $query): array => match (true) {
    $query['arriveBy'] === 'false' => $plans['late'],
    $query['preTransitModes'] === 'BIKE' => $plans['bike'],
    default => $plans['noBike'],
};

$calls = [];
$rows = $route([$depot], $from, $now, logic('options'), $fake(['pdok' => $pdok, '/plan' => $planner], $calls));
check('route_rows', array_column($rows['rows'], 'leave') === ['07:08', '07:07', '06:44', '07:14'], json_encode($rows));
check('route_uses_pdok', str_contains($calls[0]['url'], 'api.pdok.nl') && $calls[0]['q'] === '5175AX 42' && $calls[1]['toPlace'] === '51.62851394,5.06349035', json_encode($calls));
check('route_sends_utc_event_time', $calls[1]['time'] === '2027-01-05T08:00:00Z' && $calls[1]['arriveBy'] === 'true' && $calls[1]['fromPlace'] === $from);
$last = end($calls);
check('route_late_time', count($calls) === 4 && $last['arriveBy'] === 'false' && $last['time'] === '2027-01-05T06:14:00Z', json_encode($last));

$calls = [];
$route([$depot], $from, amsterdam('2027-01-05 07:30'), logic('options'), $fake(['pdok' => $pdok, '/plan' => $planner], $calls));
check('route_late_time_is_never_past', end($calls)['time'] === '2027-01-05T06:30:00Z', json_encode(end($calls)));

$calls = [];
$geocode = [['country' => 'NL', 'lat' => 52.0894, 'lon' => 5.1101]];
$rows = $route([$station], $from, $now, logic('options'), $fake(['geocode' => $geocode, '/plan' => $planner], $calls));
check('route_without_postcode', $calls[0]['text'] === 'Utrecht Centraal' && $calls[1]['toPlace'] === '52.0894,5.1101' && count($rows['rows']) === 4, json_encode($calls));

$calls = [];
$foreign = $route([$station], $from, $now, logic('options'), $fake(['geocode' => [['country' => 'BR', 'lat' => -12.9, 'lon' => -38.3]], '/plan' => $planner], $calls));
check('route_foreign_is_null', $foreign === null && count($calls) === 1);

$calls = [];
check('route_planner_down_is_empty', $route([$depot], $from, $now, logic('options'), $fake(['pdok' => $pdok], $calls))['rows'] === []);
check('route_lookup_down_is_empty', $route([$depot], $from, $now, logic('options'), $fake([], $calls))['rows'] === []);
check('route_address_not_found_is_empty', $route([$depot], $from, $now, logic('options'), $fake(['pdok' => ['response' => ['docs' => []]]], $calls))['rows'] === []);
check('route_unknown_place_is_no_trip', $route([$station], $from, $now, logic('options'), $fake(['geocode' => []], $calls)) === null);
check('route_geocoder_down_is_empty', $route([$station], $from, $now, logic('options'), $fake([], $calls))['rows'] === []);
check('route_no_trips', $route([], $from, $now, logic('options'), $fake([], $calls)) === null);

$abroadFirst = $route([$station, $depot], $from, $now, logic('options'), $fake(['geocode' => [['country' => 'BR', 'lat' => -12.9, 'lon' => -38.3]], 'pdok' => $pdok, '/plan' => $planner], $calls));
check('route_skips_to_next_trip', $abroadFirst['trip'] === $depot && count($abroadFirst['rows']) === 4);
$broken = $route([$depot], $from, $now, logic('options'), $fake(['pdok' => $pdok, '/plan' => ['itineraries' => [['startTime' => 'nope']]]], $calls));
check('route_malformed_answer_is_empty', $broken['trip'] === $depot && $broken['rows'] === []);
