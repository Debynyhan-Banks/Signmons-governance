# BR1 verified bucket object-read access

APP-013 / 3A / P08 / SA1. Review 9b13f3b, scope b8b3334e197651e8a1b0a0d9c0a2539fb8358e8b1aa5cfb96c796268f9c9dfd4, backend e01ef47. Owner explicitly approved the one-use BR1 repair and confirmed no overlap and eight-minute reachability. Decision 52a8d659a0ac48c0b1c32ee4ca3a32bf2f4e1ac6, bound operator b8c6087f62bfac9314af672155265fdcb080d981, operation 0a0ae779-5b3c-4348-9039-b0d6ce5b7e70. Start 2026-12-03T21:55:02Z, request exit 2026-12-03T22:00:32Z, cleanup 2026-12-03T22:02:02Z, purge 2026-12-03T22:03:02Z. Worker session 31107 exited 0.

At 2026-12-03T21:55:11Z the worker reported REPAIR_VERIFIED. The single etag-protected bucket IAM update was acknowledged. The semantic policy readback matched the exact planned membership addition and preserved other bindings and conditions. The persistent grant is roles/storage.legacyObjectReader for user:debynyhan@signmons.com on signmons_cloudbuild. It covers object reads throughout that bucket.

All five required permissions returned true in the postcheck: storage.buckets.get, storage.buckets.getIamPolicy, storage.buckets.setIamPolicy, storage.objects.create and storage.objects.get. BP2 previously observed storage.objects.get false. This establishes the current permission correction and leaves the historical BQ7 cause unresolved.

The worker reserved 2 CLI calls and 7 direct HTTPS requests, including 1 IAM PUT, with 0 SQL and 0 direct cache reads. Configuration comparison passed. SDK internal request count remains UNKNOWN. The receipt retains fixed categories, permission booleans and operation evidence.

Independent closeout at 2026-12-03T22:00:32Z verified the exact owned root and result binding, removed the owned artifacts and verified root absence before deadlines. Independent descendant absence was NOT_MEASURED. SDK cache was preserved and closeout made zero provider calls.

Completed the observed bucket access correction and its cleanup. BR1 is consumed. Next the implementer prepares fresh, separately authorized read-only build qualification with suitable credential coverage. The owner retains exact external and acceptance decisions. Build, application authentication and same-job Sandbox payment remain pending. Release DISABLED. AUTH_OUTCOME_UNKNOWN. Accepted 4/8, 3A OPEN, R1 newly closed 0/27. No deviation from the approved BR1 execution scope.
