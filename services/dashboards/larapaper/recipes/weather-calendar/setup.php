<?php

// Usage (inside the larapaper container): ICS_URL=... TRIP_START=lat,lon php setup.php
// Idempotent: upserts the "Weather + Calendar" and "Trip" recipes, shows them on device 2, sets
// refresh and night sleep, refreshes the data and renders the live screen.

use App\Models\Playlist;
use App\Models\PlaylistItem;
use App\Models\Plugin;
use App\Services\ImageGenerationService;
use Illuminate\Support\Str;

$device = require __DIR__.'/bootstrap.php';
$user = $device->user;

$icsUrl = getenv('ICS_URL');
$tripStart = getenv('TRIP_START');
if (! $icsUrl || ! $tripStart) {
    fwrite(STDERR, "ICS_URL or TRIP_START is not set\n");
    exit(1);
}

$pollingUrls = [
    'https://graphdata.buienradar.nl/2.0/forecast/geo/Rain3Hour?lat=52.06&lon=4.33',
    'https://graphdata.buienradar.nl/2.0/forecast/geo/Rain24Hour?lat=52.06&lon=4.33',
    'https://api.open-meteo.com/v1/forecast?latitude=52.06&longitude=4.33&models=knmi_seamless&timezone=Europe%2FAmsterdam&forecast_days=3'
        .'&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m,wind_direction_10m,wind_gusts_10m,relative_humidity_2m,is_day'
        .'&hourly=temperature_2m,weather_code,precipitation_probability'
        .'&daily=weather_code,temperature_2m_min,temperature_2m_max,precipitation_probability_max,wind_gusts_10m_max',
    'https://feeds.meteoalarm.org/feeds/meteoalarm-legacy-atom-netherlands',
    $icsUrl,
];

$plugin = Plugin::firstOrNew(['user_id' => $user->id, 'name' => 'Weather + Calendar', 'plugin_type' => 'recipe']);
$plugin->uuid ??= (string) Str::uuid();
$plugin->fill([
    'markup_language' => 'blade',
    'data_strategy' => 'polling',
    'polling_verb' => 'get',
    'polling_url' => implode("\n", $pollingUrls),
    // MeteoAlarm answers 406 to LaraPaper's default Accept: application/json.
    'polling_header' => 'Accept: */*',
    'data_stale_minutes' => 15,
    'render_markup' => buildMarkup(__DIR__),
    'configuration' => ['trip_start' => $tripStart],
])->save();

// No data of its own and never fresh, so LaraPaper asks it at every call whether it wants to show.
$tripPlugin = Plugin::firstOrNew(['user_id' => $user->id, 'name' => 'Trip', 'plugin_type' => 'recipe']);
$tripPlugin->uuid ??= (string) Str::uuid();
$tripPlugin->fill([
    'markup_language' => 'blade',
    'data_strategy' => 'polling',
    'polling_url' => null,
    'data_stale_minutes' => 0,
    'render_markup' => buildMarkup(__DIR__, 'trip.blade.php'),
    'configuration' => ['trip_start' => $tripStart],
])->save();

$playlist = Playlist::where('device_id', $device->id)->where('name', 'Default')->firstOrFail();
$item = PlaylistItem::where('playlist_id', $playlist->id)->orderBy('order')->firstOrFail();
$item->update(['plugin_id' => $plugin->id, 'mashup' => null, 'is_active' => true]);
PlaylistItem::updateOrCreate(
    ['playlist_id' => $playlist->id, 'plugin_id' => $tripPlugin->id],
    ['order' => $item->order + 1, 'is_active' => true],
);

$device->update([
    'default_refresh_interval' => 900,
    'sleep_mode_enabled' => true,
    'sleep_mode_from' => '23:00',
    'sleep_mode_to' => '06:00',
]);
$user->update(['timezone' => 'Europe/Amsterdam']);

$plugin->updateDataPayload();
$plugin->refresh();
foreach ($plugin->data_payload as $key => $source) {
    $summary = match (true) {
        ! is_array($source) => 'ERROR not a parsed response ('.get_debug_type($source).')',
        isset($source['error']) => "ERROR {$source['error']}",
        default => 'keys='.implode(',', array_keys($source)),
    };
    echo "{$key}: {$summary}\n";
}
echo 'payload bytes: '.strlen(json_encode($plugin->data_payload, JSON_PRETTY_PRINT))."\n";

$imageId = ImageGenerationService::generateImage($plugin->render('full', true, $device), $device->id);
echo "plugin={$plugin->id} trip_plugin={$tripPlugin->id} playlist_item={$item->id}\n";
echo "live={$imageId}\n";
