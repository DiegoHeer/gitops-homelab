<?php

$trips = logic('trip');
$trip = static fn (array $ical, DateTimeImmutable $now): ?array => $trips($ical, $now)[0] ?? null;
$evening = amsterdam('2027-01-04 19:00');

$event = static fn (string $title, string $start, string $end, ?string $location = null, bool $allDay = false): array => array_filter([
    'SUMMARY' => $title,
    'LOCATION' => $location,
    'DTSTART' => $allDay ? $start.'T00:00:00+00:00' : amsterdam($start)->format(DATE_ATOM),
    'DTEND' => $allDay ? $end.'T00:00:00+00:00' : amsterdam($end)->format(DATE_ATOM),
    'all_day' => $allDay,
], static fn ($value): bool => $value !== null);

$work = 'Kantoor, Kalverstraat 1, 1012 NX Amsterdam, Nederland';
$depot = 'Museum - locatie Utrecht, Domplein 9, 3512 JC Utrecht, Netherlands';
$workWeek = [
    $event('Work', '2027-01-04 09:30', '2027-01-04 18:00', $work),
    $event('Work', '2027-01-05 09:30', '2027-01-05 18:00', $work),
    $event('Work', '2027-01-06 09:30', '2027-01-06 18:00', $work),
];
$pickup = $event('Pickup', '2027-01-05 09:00', '2027-01-05 12:00', $depot);
$title = static fn (?array $found): ?string => $found['title'] ?? null;

$found = $trip(['ical' => [...$workWeek, $pickup]], $evening);
check('trip_found', $found !== null
    && $found['title'] === 'Pickup'
    && $found['location'] === $depot
    && $found['place'] === 'Utrecht · Domplein 9'
    && $found['postcode'] === '3512JC'
    && $found['number'] === '9'
    && $found['start'] == amsterdam('2027-01-05 09:00'), json_encode($found));

check('trip_skips_regular', $trip(['ical' => $workWeek], $evening) === null);
$twice = [$pickup, $event('Again', '2027-01-20 09:00', '2027-01-20 10:00', $depot)];
check('trip_allows_second_visit', $title($trip(['ical' => $twice], $evening)) === 'Pickup');

$spellings = [
    $event('Gym', '2027-01-05 10:00', '2027-01-05 12:00', 'Sporthal, Kerkstraat 15F, 1017 GA Amsterdam, Nederland'),
    $event('Gym', '2027-01-12 10:00', '2027-01-12 12:00', 'Kerkstraat 15 f, 1017GA Amsterdam'),
    $event('Gym', '2027-01-19 10:00', '2027-01-19 12:00', 'SPORTHAL, Kerkstraat 15F,  1017 GA Amsterdam'),
];
check('trip_regular_ignores_spelling', $trip(['ical' => $spellings], $evening) === null);
$noPostcode = [
    $event('Club', '2027-01-05 10:00', '2027-01-05 12:00', 'Utrecht Centraal'),
    $event('Club', '2027-01-12 10:00', '2027-01-12 12:00', ' utrecht  centraal'),
    $event('Club', '2027-01-19 10:00', '2027-01-19 12:00', 'UTRECHT CENTRAAL '),
];
check('trip_regular_without_postcode', $trip(['ical' => $noPostcode], $evening) === null);

check('trip_not_before_18', $trip(['ical' => [$pickup]], amsterdam('2027-01-04 17:59')) === null);
check('trip_from_18', $title($trip(['ical' => [$pickup]], amsterdam('2027-01-04 18:00'))) === 'Pickup');
check('trip_gone_at_start', $trip(['ical' => [$pickup]], amsterdam('2027-01-05 09:00')) === null);

check('trip_skips_all_day_and_no_location', $trip(['ical' => [
    $event('Fair', '2027-01-05', '2027-01-06', $depot, allDay: true),
    $event('Call', '2027-01-05 10:00', '2027-01-05 11:00'),
    $event('Blank', '2027-01-05 10:00', '2027-01-05 11:00', '  '),
]], $evening) === null);

check('trip_bad_event', $title($trip(['ical' => [['SUMMARY' => 'Broken', 'DTSTART' => 'nope', 'LOCATION' => $depot], $pickup]], $evening)) === 'Pickup');
check('trip_earliest_first', $title($trip(['ical' => [
    $event('Later', '2027-01-05 15:00', '2027-01-05 16:00', 'Utrecht Centraal'), $pickup,
]], $evening)) === 'Pickup');
check('trip_no_calendar', $trip([], $evening) === null);

$plain = $trip(['ical' => [$event('Lunch', '2027-01-05 12:00', '2027-01-05 13:00', "Utrecht Centraal, Utrecht")]], $evening);
check('trip_place_without_postcode', $plain['place'] === 'Utrecht Centraal' && $plain['postcode'] === null && $plain['number'] === null, json_encode($plain));
$multiline = $trip(['ical' => [$event('Lunch', '2027-01-05 12:00', '2027-01-05 13:00', "Museum\nDomplein 9\n3512 JC Utrecht")]], $evening);
check('trip_multiline_location', $multiline['postcode'] === '3512JC' && $multiline['number'] === '9', json_encode($multiline));
check('trip_skips_online_meeting', $trip(['ical' => [$event('Call', '2027-01-05 10:00', '2027-01-05 11:00', 'https://meet.example.com/abc')]], $evening) === null);
check('trip_lists_all_candidates', array_column($trips(['ical' => [
    $event('Flight', '2027-01-05 12:00', '2027-01-05 20:00', 'Madrid MAD'), $pickup,
    $event('Too far ahead', '2027-01-07 12:00', '2027-01-07 20:00', 'Utrecht Centraal'),
]], $evening), 'title') === ['Pickup', 'Flight']);
$range = $trip(['ical' => [$event('Lunch', '2027-01-05 12:00', '2027-01-05 13:00', 'Kerkstraat 12-3, 1017 GA Amsterdam')]], $evening);
check('trip_number_before_addition', $range['number'] === '12', json_encode($range));
