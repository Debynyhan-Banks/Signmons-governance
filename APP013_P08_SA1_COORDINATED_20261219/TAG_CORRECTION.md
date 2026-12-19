# APP-013 / 3A / P08 / SA1 · Owner tag-read check

**Local correction complete.** The owner approved fixing the [missing permission check](REQUEST_REVIEW.md) at governance 8af628008468efbae5a177ecdf67b319adaaf18f. [Backend 4736bd9](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/commit/4736bd99b1c19811c71fba9f7c9ef09b345df0b4) adds `artifactregistry.tags.get` to the owner's existing repository permission query. This checks the right needed to verify the image tag after a Build. It grants no access and adds no request. No current live permission result was collected.

## Review the change

1. In [transport.py](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/4736bd99b1c19811c71fba9f7c9ef09b345df0b4/evidence/APP-013/p08-sa1-release-local-20261129/transport.py#L41-L47), compare the six owner permissions against the original five in [the prior result](request_results.json). The query still uses a single POST to the signmons repository in us-east5. The existing response validator requires an exact set, regardless of order. The Build account's separate upload and download checks, final tag GET and digest match remain intact.
2. In [test_qualification.py](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/4736bd99b1c19811c71fba9f7c9ef09b345df0b4/evidence/APP-013/p08-sa1-release-local-20261129/test_qualification.py#L81-L123), inspect the explicit expected body, owner header, project, URL and invocation count. The new test failed on the old five-item body. All six subcases passed after the correction. Missing tag read, missing field, null, duplicate and HTTP 403 each returned QUALIFICATION_UNKNOWN without a receipt. A reversed complete list qualified.
3. Compare [tag_results.json](tag_results.json) with [the original request cases](request_results.json) and [ownership cases](bucket_results.json). The [replay](tag_review.py) drops each requested permission in turn and checks the previous cases using their original observation functions. Only synthetic data enters the proof ports. No SDK or provider dispatch.

| Owner response | Repository requests | CLI / direct HTTPS / cache | Result |
| --- | ---: | --- | --- |
| All six permissions | 1 | 10 / 15 / 1 | Synthetic qualification, same request count as before |
| Any one omitted, six cases | 1 each | 10 / 12 / 1 | No receipt and no subsequent registry metadata, grants, upload or submission |

The seven Build cases and 15 ownership cases matched their saved results in two runs. In particular, a later simulated tag refusal still yields BUILD_UNCONFIRMED, even with a successful terminal status. Permission or policy changes after qualification can still prevent verification. The [existing cleanup and timing limits](REQUEST_REVIEW.md) remain in force. The tightest modeled independent recovery left 42 seconds for overhead. No live timing guarantee follows.

## Reproduce offline

Use focused governance with its sibling backend at 4736bd99b1c19811c71fba9f7c9ef09b345df0b4. Run from governance root.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B -m tabnanny tag_review.py
python3 -I -B tag_review.py | cmp - tag_results.json
cd "../../signmons-backend-r08-recovery/evidence/APP-013/p08-sa1-release-local-20261129"
python3 -I -B -m tabnanny transport.py test_qualification.py
python3 -B -m unittest test_qualification.CollectorTests.test_owner_repository_tag_read_required_in_single_qualification_request
python3 -B -m unittest test_release test_qualification test_integration test_lifecycle
```

The old scripts' standalone entry points remain bound to their historical revisions. The new replay verifies the pinned backend, current manifest, disabled release and original evidence before comparison. The new SA1 manifest SHA-256 is `a006c7853be03883cd3f8a53320a257637e1ab4c54e0e4e4d68c2046f223a6c8`. Ten dependent manifest files changed across SA1, key correction, native entry, HTTPS output and connected packet. No receipt was edited. A synthetic matching receipt passed the binding validator. Substituting the actual 4af20dc manifest digest failed with QUALIFICATION_BINDING.

## Validation and limits

- 130 runner tests and the separate native provenance test passed. Source checks, architecture, lint, disposable application build, frozen baseline, cross-repository checks, 25 governance tests and whitespace checks passed. The build generated a private Prisma client without running a migration.
- An initial disposable test copy used a dependency link. The sandbox blocked client generation and the suite failed. A private dependency copy fixed the build. Restoring the Dockerfile fixture resolved the packaging failure. Four assertions across calendar review and SMS retry HTTP suites still failed in the temporary copy. The cause of that difference remains unconfirmed. In the actual focused backend, both suites passed together (73 tests) and the complete application suite passed twice, including CI mode (2,706 passed, three skipped each). No application or fixture source was changed for these runs.
- Browser and database QA do not apply to this offline request change. No live credential, cloud, IAM, billing, deployment, SQL, customer or payment action occurred. The [card](CARD.md) records ownership and remaining unknowns.

**Next checkpoint.** Keep [the proposed window](README.md) relative until the owner chooses a future two-hour start with no overlap. Engineering must bind the new source and recheck configuration and authority for fresh preparation. The first live step would require its own timely approval. The prior checks, renewal and approvals cannot be reused. Never treat this local change as a grant or as confirmation of current access. USD 0 authorized. Automated qualification UNKNOWN. Release DISABLED. AUTH_OUTCOME_UNKNOWN. 3A open, walkthrough 4/8, R1 newly closed 0/27. No scope deviation.
