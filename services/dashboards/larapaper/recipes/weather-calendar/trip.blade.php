{{-- Trip options for the next unusual place. Shown on a button click only. Built by build.php; do not paste into LaraPaper by hand. --}}
{{-- logic:trip --}}
{{-- logic:options --}}
{{-- logic:fetch --}}
{{-- logic:route --}}
{{-- logic:skip --}}
@php
    $now = \Carbon\CarbonImmutable::now('Europe/Amsterdam');
    $route = $data['TRIP_ROUTE'] ?? null;
    $skip = false;
    if ($route !== null) {
        // Fixture.
        $route['trip']['start'] = \Carbon\CarbonImmutable::parse($route['trip']['start'], 'Europe/Amsterdam');
    } else {
        // The normal screen already polls the calendar, and its last showing tells a click from a timer call.
        $normal = \App\Models\PlaylistItem::with('plugin')->whereHas('plugin', fn ($query) => $query->where('name', 'Weather + Calendar'))->first();
        $shownAt = $normal?->last_displayed_at?->toDateTimeImmutable();
        $skip = $skipLogic($shownAt, $now, true);
        if (! $skip) {
            $ical = $normal->plugin->data_payload['IDX_4'] ?? [];
            $route = rescue(fn () => $routeLogic($tripLogic($ical, $now), $config['trip_start'], $now, $optionsLogic, $fetchLogic), null, false);
            $skip = $skipLogic($shownAt, $now, ($route['rows'] ?? []) !== []);
        }
    }
@endphp

@if ($skip)
<script>window.TRMNL_SKIP_DISPLAY = true;</script>
@else
@php $trip = $route['trip']; @endphp
<x-trmnl::view size="{{ $size }}">
<div style="width: 100%; height: 100%; box-sizing: border-box; padding: 14px 20px 12px; display: flex; flex-direction: column; color: #000000; background: #ffffff; white-space: nowrap;">

    <div style="display: flex; justify-content: space-between; gap: 20px; border-bottom: 2px solid #000000; padding-bottom: 8px;">
        <div style="display: flex; flex-direction: column; min-width: 0;">
            <span style="font-size: 28px; font-weight: 800; line-height: 1.2; overflow: hidden; text-overflow: ellipsis;">{{ $trip['title'] }}</span>
            <span style="font-size: 16px; font-weight: 500; overflow: hidden; text-overflow: ellipsis;">{{ $trip['place'] }}</span>
        </div>
        <div style="display: flex; flex-direction: column; align-items: flex-end; flex-shrink: 0;">
            <span style="font-size: 20px; font-weight: 800; line-height: 1.3;">{{ $trip['start']->format('D j F') }}</span>
            <span style="font-size: 16px; font-weight: 700;">Starts {{ $trip['start']->format('H:i') }}</span>
        </div>
    </div>

    @foreach ($route['rows'] as $row)
        @php
            $late = $row['lateMinutes'] > 0;
            $firstLate = $late && ! $loop->first && $route['rows'][$loop->index - 1]['lateMinutes'] === 0;
            $divider = match (true) {
                $loop->first => '',
                $firstLate => 'border-top: 2px solid #000000;',
                default => 'border-top: 1px dashed #aaaaaa;',
            };
            $small = count($row['steps']) > 6;
        @endphp
        <div style="flex: 1; max-height: 92px; display: flex; align-items: center; gap: 14px; {{ $divider }}">
            <div style="width: 112px; flex-shrink: 0; display: flex; flex-direction: column; line-height: 1.1;">
                <span style="font-size: 34px; font-weight: 800; letter-spacing: -1px;">{{ $row['leave'] }}</span>
                <span style="font-size: 15px; font-weight: 600;">there {{ $row['arrive'] }}</span>
            </div>
            <div style="flex: 1; min-width: 0; overflow: hidden; display: flex; align-items: center; gap: {{ $small ? 3 : 5 }}px; font-size: {{ $small ? 12 : 14 }}px; line-height: 1.2;">
                @foreach ($row['steps'] as $step)
                    @if (in_array($step['mode'], ['Bike', 'Walk'], true))
                        <div style="display: flex; flex-direction: column; flex-shrink: 0; padding: 0 {{ $small ? 1 : 3 }}px;">
                            <span style="font-weight: 700;">{{ $step['mode'] }}</span>
                            <span style="font-weight: 500;">{{ $step['minutes'] }} min</span>
                        </div>
                    @else
                        <div style="display: flex; flex-direction: column; flex-shrink: 0; border: 2px solid #000000; border-radius: 5px; padding: 3px {{ $small ? 4 : 7 }}px; {{ $step['mode'] === 'Train' ? 'background: #000000; color: #ffffff;' : '' }}">
                            <span style="font-weight: 800;">{{ trim($step['mode'].' '.$step['line']) }}</span>
                            <span style="font-weight: 600;">{{ $step['at'] }}</span>
                            <span style="font-size: 11px; font-weight: 600;">{!! $step['platform'] ? e($step['platform']) : '&nbsp;' !!}</span>
                        </div>
                    @endif
                @endforeach
            </div>
            <div style="width: 84px; flex-shrink: 0; display: flex; flex-direction: column; align-items: flex-end; line-height: 1.3;">
                <span style="font-size: 17px; font-weight: 800;">{{ $row['duration'] }}</span>
                @if ($late)
                    <span style="font-size: 13px; font-weight: 800; background: #000000; color: #ffffff; border-radius: 3px; padding: 1px 6px;">{{ $row['lateMinutes'] }} min late</span>
                @else
                    <span style="font-size: 13px; font-weight: 500;">{{ $row['changes'] }} {{ $row['changes'] === 1 ? 'change' : 'changes' }}</span>
                @endif
            </div>
        </div>
    @endforeach

    <span style="margin-top: auto; align-self: flex-end; font-size: 11px; font-weight: 500; color: #555555;">Updated {{ $now->format('H:i') }}</span>
</div>
</x-trmnl::view>
@endif
