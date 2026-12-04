# SA1 Artifact Registry IAM policy correction proposal

APP-013 / 3A / P08 / SA1. Source 64c506e. This prerequisite supports the candidate Build used to investigate unresolved same-job Sandbox authentication. The acceptance criterion remains same-job Sandbox payment and signed event. Owner approval is required before changing the material Build policy prerequisite.

## Confirmed discrepancy

The pinned SDK 583.0.0 standalone repository IAM read and the read inside repository add/remove omit options.requestedPolicyVersion. An offline fixture executed the exact SDK declarative request generators and typed Artifact Registry serialization. Both real repository shapes omitted the field and the explicit version-3 control emitted it. The write serializes the policy version and etag returned by that read. The current Build's completeness guarantee therefore does not cover an existing conditional repository grant. The current live repository's conditional-policy state is unknown. No live Build was invoked for this finding.

The installed Storage and project paths do request version 3 and retain the returned etag. Storage uses its bindings and etag projection and sets version 3 in the outgoing policy. The confirmed omission is limited to Artifact Registry.

## Proposed correction and evidence

Move only the existing repository policy read, exact grant and exact revocation to the existing bounded HTTPS transport. Request a complete version-3 policy. Require a typed nonempty etag and use that same value for the subsequent full-policy write. Build sends the documented policy envelope, preserves the exact contents of unrelated bindings and condition expressions, and changes only its reviewed temporary repository member. Reject stale etag, missing etag, malformed or lossy policy, existing ambiguous target membership and mismatched readback. No automatic retry. Use a fresh validated snapshot for cleanup and retain only safe policy evidence. Require acknowledged and verified ownership of the repository grant before removing it. An ambiguous or rejected grant, an interruption before verified ownership is recorded, or a later ownership conflict must leave the matching member untouched and report uncertainty. If ownership needs a durable marker, keep only a scoped digest and status. The Cloud Build service account, project, bucket, repository, identity permission and temporary member remain the existing exact values. The IAM repair on the service account is a separate policy surface.

Before coding review exact files, semantic change to each request vector, current manifest closure, HTTPS and CLI call accounting including normal and independent cleanup, and response shape fixtures for explicit v3 with conditions, a lower provider response version without conditions, missing etag, conflict, already-present target, exact add/remove/readback, timeout and interruption. Prove that writes preserve unrelated bindings and that cleanup uses the current etag. Requalify against the corrected source and obtain separate exact approval for external work. The pending Build stays on hold until repository policy preservation is verified. A read-only qualification can still establish its own bounded observations.

- [Artifact Registry getIamPolicy](https://docs.cloud.google.com/artifact-registry/docs/reference/rest/v1/projects.locations.repositories/getIamPolicy)
- [Artifact Registry setIamPolicy](https://docs.cloud.google.com/artifact-registry/docs/reference/rest/v1/projects.locations.repositories/setIamPolicy)
- [Artifact Registry policy versions and etags](https://docs.cloud.google.com/artifact-registry/docs/reference/rest/v1/Policy)
