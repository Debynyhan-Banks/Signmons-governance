# Node config blob redirect compatibility review

APP-013 / 3A / P08 / SA1. Backend b582a4b. RG1 result and independent closeout are recorded at 60e3866. The approved existing Node image reached config retrieval and returned a redirect. The exact status and destination were not retained. BQ9's historical failure remains unknown. The same-job Sandbox payment and signed-event criterion remains open. This compatibility review supports the candidate Build used to investigate application authentication.

Docker Hub documents a 307 redirect for blob retrieval, including configuration objects. Its current official allowlist identifies production.cloudfront.docker.com for pulls. That is a supported candidate destination. RG1 does not establish that it was the actual redirect target. The operator correctly refused the redirect under its approved scope.

Proposed smallest correction for separate owner review is a single explicit Docker Hub Node config transition on 307 to HTTPS on precisely production.cloudfront.docker.com at the default HTTPS port. Reject malformed or ambiguous URLs, relative targets, user information, fragments and every unlisted host. Use a separate header-minimal GET that forwards neither the registry bearer token nor cloud headers. Keep signed URL parameters and bodies transient. Do not follow any second redirect. Verify the blob against the config digest from the pinned manifest and apply the existing platform assertion before returning success. If this documented destination does not match, stop with a fixed category and revisit the scope based on evidence. The existing refusal remains in force on the builder and all other steps.

Count the extra possible GET as an explicit qualification ledger request under the existing stage ceiling. Review the new maximum of six Node requests and eleven registry requests across both images, the source digest closure and the revised finite call accounting before coding. Reuse existing local registry wire fixtures for allowed and denied destinations, header stripping, chained redirect refusal, incorrect digest, wrong platform and both normal registry chains. Preserve independent closeout. Local implementation and any live follow-up require separate exact approvals. The alternative of classifying the destination without following it is useful if the owner wants observed destination evidence before authorizing a new host. Today’s expired or expiring IAM and credential windows cannot be reused.

- [Docker Hub blob retrieval](https://docs.docker.com/reference/api/registry/latest/operations/GetBlob/)
- [Docker allowlist](https://docs.docker.com/desktop/enterprise/allow-list/)

Build is held. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8. No scope deviation.
