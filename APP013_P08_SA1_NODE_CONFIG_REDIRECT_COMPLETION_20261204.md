# Controlled Node config redirect verified locally

APP-013 / 3A / P08 / SA1. Backend f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed. Review 217dd55 and recorded local instruction fc9c179.

When the pinned Node config request returns 307, qualification can now reserve one additional HTTPS GET to the exact documented production.cloudfront.docker.com host on port 443. The second request starts with empty headers and cannot follow another redirect. The returned config must match the digest from the manifest and satisfy the existing linux/amd64 check. The redirected URL and signed parameters remain transient. The builder flow and redirects on other steps follow the existing refusal path.

All 112 Python tests and 25 governance tests passed. Current and committed source guards verified the three approved code/test files and 45 digest updates across ten manifests. The qualification HTTPS planning minimum is 24 and the exact read-only ceiling is still 40. Unit fixtures verified the request accounting, token stripping, destination refusals, refusal to chain, and independent digest and platform failures. An intermediate fixture used malformed JSON for the bad-digest case. The corrected fixture used valid JSON and passed the qualification rerun. Architecture, frozen baseline, consistency and whitespace checks passed. No scope deviation.

RG1 did not retain the live destination and the CDN match remains unverified. The next checkpoint is a separately approved public metadata-only proof on this corrected source. Fresh read-only qualification and subsequent Build require their own approvals and prerequisites. Build is held. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8, 3A open, R1 newly closed 0/27.
