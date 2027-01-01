<?php

// Turns Transitous answers into at most 4 rows: up to 3 that arrive on time (latest departure first), then late ones.
return static function (array $plans, DateTimeImmutable $start, DateTimeImmutable $now): array {
    $tz = new DateTimeZone('Europe/Amsterdam');
    $maxRows = 4;
    $maxOnTime = 3;
    $parkBike = '-5 minutes';
    $modes = [
        'BIKE' => 'Bike', 'WALK' => 'Walk', 'TRAM' => 'Tram', 'BUS' => 'Bus', 'COACH' => 'Bus', 'SUBWAY' => 'Metro', 'FERRY' => 'Ferry',
        'REGIONAL_RAIL' => 'Train', 'REGIONAL_FAST_RAIL' => 'Train', 'HIGHSPEED_RAIL' => 'Train', 'LONG_DISTANCE' => 'Train', 'NIGHT_RAIL' => 'Train', 'SUBURBAN' => 'Train',
    ];
    $local = static fn (string $time): DateTimeImmutable => (new DateTimeImmutable($time))->setTimezone($tz);
    $minutes = static fn (DateTimeImmutable $from, DateTimeImmutable $to): int => (int) ceil(($to->getTimestamp() - $from->getTimestamp()) / 60);
    $isRide = static fn (array $leg): bool => ! in_array($leg['mode'], ['BIKE', 'WALK'], true);

    $duration = static function (int $total): string {
        [$hours, $rest] = [intdiv($total, 60), $total % 60];

        return trim(($hours > 0 ? "{$hours} h " : '').($rest > 0 ? ($hours > 0 ? $rest : "{$rest} min") : ''));
    };

    $step = static function (array $leg, DateTimeImmutable $at) use ($modes, $local, $minutes): array {
        $mode = $modes[$leg['mode']] ?? ucfirst(strtolower($leg['mode']));
        $track = $leg['from']['track'] ?? null;

        return [
            'mode' => $mode,
            'line' => $mode === 'Train' ? '' : (string) ($leg['routeShortName'] ?? ''),
            'at' => $at->format('H:i'),
            'minutes' => $minutes($local($leg['startTime']), $local($leg['endTime'])),
            'platform' => $track === null ? null : ($mode === 'Train' ? 'Track ' : 'Stop ').$track,
        ];
    };

    $option = static function (array $itinerary) use ($start, $parkBike, $local, $minutes, $isRide, $duration, $step): array {
        $legs = $itinerary['legs'];
        $rides = count(array_filter($legs, $isRide));
        $last = count($legs) - 1;
        $leave = $local($itinerary['startTime']);
        if ($legs[0]['mode'] === 'BIKE' && $rides > 0) {
            $leave = $leave->modify($parkBike);
        }
        $steps = [];
        foreach ($legs as $index => $leg) {
            $isTransferWalk = $leg['mode'] === 'WALK' && $index > 0 && $index < $last;
            if (! $isTransferWalk) {
                $steps[] = $step($leg, $index === 0 ? $leave : $local($leg['startTime']));
            }
        }
        $arrive = $local($itinerary['endTime']);

        return [
            'leavesAt' => $leave,
            'arrivesAt' => $arrive,
            'leave' => $leave->format('H:i'),
            'arrive' => $arrive->format('H:i'),
            'duration' => $duration($minutes($leave, $arrive)),
            'changes' => max(0, $rides - 1),
            'lateMinutes' => max(0, $minutes($start, $arrive)),
            'bike' => in_array('Bike', array_column($steps, 'mode'), true),
            'steps' => $steps,
        ];
    };

    $options = [];
    foreach ($plans as $plan) {
        foreach ([...$plan['direct'] ?? [], ...$plan['itineraries'] ?? []] as $itinerary) {
            if (array_filter($itinerary['legs'], static fn (array $leg): bool => $leg['cancelled'] ?? false) !== []) {
                continue;
            }
            $candidate = $option($itinerary);
            if ($candidate['leavesAt'] >= $now) {
                $options[$candidate['leave'].json_encode($candidate['steps'])] = $candidate;
            }
        }
    }

    // Leaving earlier without arriving earlier is no choice; bike and no-bike are compared apart.
    $isUseful = static function (array $option, string $key) use ($options): bool {
        foreach ($options as $otherKey => $other) {
            $asGood = $other['leavesAt'] >= $option['leavesAt'] && $other['arrivesAt'] <= $option['arrivesAt'];
            $better = $other['leavesAt'] > $option['leavesAt'] || $other['arrivesAt'] < $option['arrivesAt'];
            if ($otherKey !== $key && $other['bike'] === $option['bike'] && $asGood && $better) {
                return false;
            }
        }

        return true;
    };
    $options = array_filter($options, $isUseful, ARRAY_FILTER_USE_BOTH);

    $onTime = array_values(array_filter($options, static fn (array $option): bool => $option['lateMinutes'] === 0));
    $late = array_values(array_filter($options, static fn (array $option): bool => $option['lateMinutes'] > 0));
    usort($onTime, static fn (array $a, array $b): int => $b['leavesAt'] <=> $a['leavesAt']);
    usort($late, static fn (array $a, array $b): int => $a['arrivesAt'] <=> $b['arrivesAt']);

    // Diego bikes to the station, so one row without the bike is enough, unless there are too few with it.
    $byBike = array_filter($onTime, static fn (array $option): bool => $option['bike']);
    $byFoot = array_filter($onTime, static fn (array $option): bool => ! $option['bike']);
    $preferred = [...array_slice($byFoot, 0, 1), ...$byBike, ...array_slice($byFoot, 1)];
    $rows = array_slice($preferred, 0, $maxOnTime);
    usort($rows, static fn (array $a, array $b): int => $b['leavesAt'] <=> $a['leavesAt']);
    $rows = [...$rows, ...array_slice($late, 0, $maxRows - count($rows))];

    return array_map(static fn (array $row): array => array_diff_key($row, ['leavesAt' => 1, 'arrivesAt' => 1]), $rows);
};
