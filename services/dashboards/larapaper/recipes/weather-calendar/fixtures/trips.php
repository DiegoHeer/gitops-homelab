<?php

// Trip screen scenarios. "Now" is pinned to 2027-01-04 19:00 Europe/Amsterdam.

$tz = new DateTimeZone('Europe/Amsterdam');
$start = new DateTimeImmutable('2027-01-05 09:00', $tz);
$options = require __DIR__.'/../logic/options.php';
$plans = require __DIR__.'/plans.php';
$rows = $options($plans, $start, new DateTimeImmutable('2027-01-04 19:00', $tz));
$lateRows = $options($plans, $start, new DateTimeImmutable('2027-01-05 07:10', $tz));

$route = static fn (array $rows, array $trip = []): array => ['TRIP_ROUTE' => [
    'trip' => $trip + ['title' => 'Pickup of parts', 'place' => 'Loon op Zand · De Hoogt 42', 'start' => '2027-01-05 09:00'],
    'rows' => $rows,
]];
$manySteps = $rows;
array_splice($manySteps[1]['steps'], 2, 0, [
    ['mode' => 'Metro', 'line' => 'E', 'at' => '07:25', 'minutes' => 9, 'platform' => 'Stop 2'],
    ['mode' => 'Train', 'line' => '', 'at' => '07:40', 'minutes' => 9, 'platform' => 'Track 12b'],
]);

return [
    'trip_normal' => $route($rows),
    'trip_only_late' => $route($lateRows),
    'trip_many_steps' => $route($manySteps),
    'trip_one_row_long_title' => $route(array_slice($rows, 0, 1), [
        'title' => 'Birthday dinner with the whole family and a very long title',
        'place' => "'s-Hertogenbosch · Burgemeester Loeffplein 70 achterzijde links",
    ]),
];
