<?php

$skip = logic('skip');
$now = amsterdam('2027-01-04 19:13');

check('skip_no_rows', $skip(amsterdam('2027-01-04 19:10'), $now, false) === true);
check('skip_timer_call', $skip(amsterdam('2027-01-04 19:00'), $now, true) === true);
check('skip_click', $skip(amsterdam('2027-01-04 19:00:01'), $now, true) === false);
check('skip_never_shown', $skip(null, $now, true) === true);
