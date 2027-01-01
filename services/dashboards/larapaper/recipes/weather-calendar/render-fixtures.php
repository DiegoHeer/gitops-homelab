<?php

// Usage (inside the larapaper container): php render-fixtures.php
// Renders every fixture scenario to a PNG in LaraPaper's generated/ folder, printing "<name>=<uuid>".
// Uses an unsaved plugin and generateImageFromModel, so the device's current screen never changes.

use App\Models\Plugin;
use App\Services\ImageGenerationService;
use Carbon\Carbon;
use Carbon\CarbonImmutable;

$device = require __DIR__.'/bootstrap.php';
$scenarios = [
    ['layout.blade.php', '2026-10-29 08:30', require __DIR__.'/fixtures/scenarios.php'],
    ['trip.blade.php', '2027-01-04 19:00', require __DIR__.'/fixtures/trips.php'],
];

foreach ($scenarios as [$layoutFile, $now, $payloads]) {
    Carbon::setTestNow(CarbonImmutable::parse($now, 'Europe/Amsterdam'));
    $markup = buildMarkup(__DIR__, $layoutFile);
    foreach ($payloads as $name => $payload) {
        $plugin = (new Plugin)->forceFill([
            'name' => "Fixture: {$name}",
            'plugin_type' => 'recipe',
            'markup_language' => 'blade',
            'render_markup' => $markup,
            'data_payload' => $payload,
        ]);
        $imageId = ImageGenerationService::generateImageFromModel($plugin->render('full', true, $device), $device->deviceModel);
        echo "{$name}={$imageId}\n";
    }
}
