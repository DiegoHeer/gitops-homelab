<?php

// GET JSON through LaraPaper's cache; null on failure. Needs Laravel, so tests pass their own fetcher instead.
return static function (string $url, array $query): ?array {
    $key = 'trmnl-trip:'.md5($url.json_encode($query));
    $cached = \Illuminate\Support\Facades\Cache::get($key);
    if ($cached !== null) {
        return $cached['answer'];
    }

    try {
        $response = \Illuminate\Support\Facades\Http::withUserAgent('trmnl-trip-screen/1.0 (https://github.com/DiegoHeer/gitops-homelab)')
            ->timeout(8)
            ->get($url, $query);
        $answer = $response->successful() ? $response->json() : null;
    } catch (\Illuminate\Http\Client\ConnectionException) {
        $answer = null;
    }

    $expires = match (true) {
        ! is_array($answer) => now()->addMinutes(2),
        str_ends_with($url, '/plan') => now()->addMinutes(10),
        default => now()->addDays(7),
    };
    $answer = is_array($answer) ? $answer : null;
    \Illuminate\Support\Facades\Cache::put($key, ['answer' => $answer], $expires);

    return $answer;
};
