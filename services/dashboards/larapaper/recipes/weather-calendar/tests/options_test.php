<?php

$options = logic('options');
$plans = require __DIR__.'/../fixtures/plans.php';
$start = amsterdam('2027-01-05 09:00');
$evening = amsterdam('2027-01-04 19:00');

$leg = static fn (string $mode, string $from, string $to, array $extra = []): array => $extra + [
    'mode' => $mode, 'startTime' => $from, 'endTime' => $to, 'cancelled' => false, 'from' => ['name' => 'X'],
];
$trip = static fn (array ...$legs): array => ['startTime' => $legs[0]['startTime'], 'endTime' => end($legs)['endTime'], 'legs' => $legs];
$answer = static fn (array ...$itineraries): array => ['direct' => [], 'itineraries' => $itineraries];
$leaves = static fn (array $rows): array => array_column($rows, 'leave');

$rows = $options($plans, $start, $evening);

// Bike leg starts at 07:13; 5 minutes to park make it 07:08.
check('options_park_time', $rows[0]['leave'] === '07:08' && $rows[0]['steps'][0] === ['mode' => 'Bike', 'line' => '', 'at' => '07:08', 'minutes' => 10, 'platform' => null], json_encode($rows[0]));
check('options_row_values', $rows[0]['arrive'] === '08:57' && $rows[0]['duration'] === '1 h 49' && $rows[0]['changes'] === 2 && $rows[0]['lateMinutes'] === 0 && $rows[0]['bike'] === true, json_encode($rows[0]));
check('options_steps', array_map(static fn (array $s): string => "{$s['mode']}|{$s['line']}|{$s['at']}|{$s['platform']}", $rows[0]['steps'])
    === ['Bike||07:08|', 'Train||07:23|Track 4', 'Bus|330|08:31|Stop C', 'Bus|136|08:49|', 'Walk||08:54|'], json_encode($rows[0]['steps']));
// 06:59 without the bike is gone: 07:07 without the bike arrives at the same time.
check('options_order', $leaves($rows) === ['07:08', '07:07', '06:44', '07:14'], json_encode($leaves($rows)));
check('options_one_late', $rows[3]['leave'] === '07:14' && $rows[3]['arrive'] === '09:10' && $rows[3]['lateMinutes'] === 10, json_encode($rows[3]));
check('options_max_four', count($rows) === 4);
check('options_duration_pads_minutes', $options(['bike' => [], 'noBike' => [], 'late' => $plans['late']], $start, amsterdam('2027-01-05 07:40'))[0]['duration'] === '2 h 07');

$bikes = $answer(
    $trip($leg('BIKE', '2027-01-05T07:00:00Z', '2027-01-05T07:10:00Z'), $leg('BUS', '2027-01-05T07:10:00Z', '2027-01-05T07:50:00Z')),
    $trip($leg('BIKE', '2027-01-05T06:50:00Z', '2027-01-05T07:00:00Z'), $leg('BUS', '2027-01-05T07:00:00Z', '2027-01-05T07:40:00Z')),
    $trip($leg('BIKE', '2027-01-05T06:40:00Z', '2027-01-05T06:50:00Z'), $leg('BUS', '2027-01-05T06:50:00Z', '2027-01-05T07:30:00Z')),
);
$onFoot = $answer($trip($leg('WALK', '2027-01-05T06:00:00Z', '2027-01-05T06:10:00Z'), $leg('BUS', '2027-01-05T06:10:00Z', '2027-01-05T07:30:00Z')));
$kept = $options(['bike' => $bikes, 'noBike' => $onFoot, 'late' => []], $start, $evening);
check('options_no_bike_kept', $leaves($kept) === ['07:55', '07:45', '07:00'], json_encode($leaves($kept)));
check('options_without_any_no_bike', $leaves($options(['bike' => $bikes, 'noBike' => [], 'late' => []], $start, $evening)) === ['07:55', '07:45', '07:35']);

$missed = $options($plans, $start, amsterdam('2027-01-05 07:10'));
check('options_refill_when_missed', $leaves($missed) === ['07:14', '07:38', '07:44', '08:08']
    && array_column($missed, 'arrive') === ['09:10', '09:27', '09:51', '10:03'], json_encode([$leaves($missed), array_column($missed, 'arrive')]));

$cancelled = $plans;
$cancelled['bike']['itineraries'][4]['legs'][1]['cancelled'] = true;
check('options_cancelled_dropped', $leaves($options($cancelled, $start, $evening))[0] === '07:07');

$ride = ['direct' => [$trip($leg('BIKE', '2027-01-05T07:40:00Z', '2027-01-05T08:00:00Z'))], 'itineraries' => []];
$direct = $options(['bike' => $ride, 'noBike' => [], 'late' => []], $start, $evening);
check('options_direct_bike', count($direct) === 1 && $direct[0]['leave'] === '08:40' && $direct[0]['changes'] === 0 && $direct[0]['duration'] === '20 min', json_encode($direct));

$summer = $options(['bike' => $answer($trip($leg('WALK', '2027-03-28T08:00:00Z', '2027-03-28T08:05:00Z'), $leg('TRAM', '2027-03-28T08:05:00Z', '2027-03-28T09:05:00Z', ['routeShortName' => '9']))), 'noBike' => [], 'late' => []], amsterdam('2027-03-28 12:00'), amsterdam('2027-03-27 19:00'));
check('options_summer_time', $summer[0]['leave'] === '10:00' && $summer[0]['arrive'] === '11:05' && $summer[0]['steps'][1]['line'] === '9', json_encode($summer));

$same = $answer($trip($leg('WALK', '2027-01-05T07:00:00Z', '2027-01-05T07:10:00Z'), $leg('BUS', '2027-01-05T07:10:00Z', '2027-01-05T07:50:00Z')));
check('options_no_duplicates', count($options(['bike' => $same, 'noBike' => $same, 'late' => []], $start, $evening)) === 1);
check('options_empty', $options(['bike' => [], 'noBike' => [], 'late' => []], $start, $evening) === []);
