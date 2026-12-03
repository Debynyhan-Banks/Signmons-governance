# IP1 verified the build service account permission gap

APP-013 / 3A / P08. Backend e01ef47, exact review dde0b32, scope a243c79a462908967491ebaf3b2863b482d05eb978e82ba973ce43ca0a417767, decision bcc23fcad8b636f4f10c80c20fa9a80fb9e649d9, operator c2c83780764ba5d3be06b7a90b0736f0df85f756, operation a2cb3ddc-5805-468f-97ce-beb43b655cd5. The owner approved this one-time read, confirmed no overlap and confirmed four-minute reachability. Start 2026-12-03T22:41:02Z, dispatch cutoff 2026-12-03T22:42:32Z, local closeout end 2026-12-03T22:44:02Z, purge end 2026-12-03T22:45:02Z. Worker 10914 exited 0.

At 2026-12-03T22:41:07Z Google Cloud returned HTTP 200 on the same IAM test descriptor and 10-second bound used by BQ8. Using the explicitly selected company principal debynyhan@signmons.com, on signmons-build@signmons.iam.gserviceaccount.com, the observed permissions were iam.serviceAccounts.get=true, iam.serviceAccounts.actAs=true and iam.serviceAccounts.getAccessToken=false. This establishes a specific current gap for the planned build. BQ8's historical response and cause were not retained. IP1 used a transient company-user token command whereas BQ8 read the cache.

Two CLI reservations and one direct read-only HTTPS request, with zero SQL and zero direct cache queries. Configuration comparison passed. SDK internal request count remains UNKNOWN. No IAM mutation or service-account token generation.

Independent cleanup at 2026-12-03T22:42:32Z verified the bound attempt and owned inventory and removed the exact local root. Absence was verified before both deadlines. SDK cache was preserved. Independent descendant absence was NOT_MEASURED. Cleanup made zero provider calls. IP1 is consumed and attendance released.

Google Cloud IAM administrator handoff: the requesting principal is user:debynyhan@signmons.com, the target is service account signmons-build@signmons.iam.gserviceaccount.com in project signmons, and the single missing permission is iam.serviceAccounts.getAccessToken. Review the narrowest account-scoped way to confer that permission or identify the policy blocking it. The build flow uses this permission for short-lived credentials of its intended separate build identity. An administrator should review that resulting authority and verify effective access after any separately approved repair. Implementer owns evidence and the bounded correction proposal if requested. Owner retains IAM, build, external and acceptance decisions.

Release DISABLED. AUTH_OUTCOME_UNKNOWN. Accepted 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.
