# SA1-R2-A2 service-account boolean default correction

APP-013 / 3A / P08. **Local correction proposal only; exact implementation decision pending.** Backend base8b40ad6d6049bc4487ec167b7b366aac948cc5ef; governance base41dbbcfa8f8fdcd1b38a5b518b77ed77a200610b. No backend change, new provider read, executable packet or attendance. BI1/BQ2 remain consumed, and their immutable observations are not rewritten.

## Criterion, evidence and interpretation

The unchanged section3A exit is authentic same-job Sandbox settlement with its durable payment gate. SA1's controlled diagnostic release remains an intermediate prerequisite for unresolved authentication. This proposal corrects only the existing build qualification's service-account JSON predicate; it does not qualify the build or complete that customer criterion.

BI1 result41dbbcf observed matching build-account email with disabled absent on November29 at7:27:55p.m.Eastern. Command return and configuration stability passed; local root purge was verified7:28:52p.m. This is current output-shape evidence. It does not establish BQ2's historical response/cause, and the BI1 fixed category is not retroactively changed to EXPLICIT_ENABLED. The service-agent response was not read live.

The [official IAM schema](https://raw.githubusercontent.com/googleapis/googleapis/master/google/iam/admin/v1/iam.proto) declares ServiceAccount.disabled as an output-only proto3 bool without explicit presence. [Proto3 defaults](https://protobuf.dev/programming-guides/proto3/#default) assign false to an absent boolean; [ProtoJSON serialization](https://protobuf.dev/programming-guides/json/#presence-and-default-values) normally omits implicit fields with their default value. Combining those contracts supports interpreting absence as disabled:false only for this successful, exact ServiceAccount projection. This is a source-based interpretation, not an additional live state measurement or usable-access proof.

The actual installed SDK583 generated-message/Describe/json(email,disabled) boundary was exercised for both target identities with false, true, omitted, null,0 and stringfalse. False/true survive; omitted stays omitted;0/string reject decoding. Null becomes omitted. [ProtoJSON null semantics](https://protobuf.dev/programming-guides/json/#null-values) likewise treat null input as unset. The collector sees SDK output, so it cannot distinguish provider omission from provider null normalized by the SDK. This proposed correction accepts that already-normalized omission. It does NOT promise rejection of provider-wire null/duplicate/unknown fields the SDK has already normalized or projected away. Explicit null, duplicate keys or unknown fields still present at our CLI JSON boundary remain rejected. No raw-provider parser or broader transport rewrite is proposed.

Ten actual unchanged collector fixture runs confirm explicitfalse succeeds and omitted/true/null/0 fail at each identity boundary, with owned ports closed. Twelve actual installed-SDK cases verify the projection behavior above. Network/process/private-path audit guards prevented real external or private access during witnesses; SDK client Get alone was inert. No proposed behavior has been applied or tested as implemented.

## Exact proposed behavior and finite files

Replace only the two existing predicates in qualification.py: require a dict with exactly email or email+disabled, the unchanged exact expected email, and disabled either absent or the actual Boolean False. Keep the existing QUALIFY_BUILD_IDENTITY / QUALIFY_SERVICE_AGENT codes. No general truthiness test:0,empty strings, lists, dictionaries and null must not count as false. Explicittrue always refuses. The existing source patch binds exact before/after bytes; no helper, new module or public interface is added.

Apply the same predicate to the fixed build principal and the service-agent email already derived from the validated project number. Their distinct identities and subsequent service-agent policy check stay exact. Apply it only in BuildQualification.collect; no deploy/native enablement/cleanup predicate changes, changed CLI vector, output projection, timeout, call count or retry. Metadata acceptance never substitutes for effective-permission checks, post-grant access, credentials, current qualification or release adoption.

Exactly12 existing backend paths: qualification.py, test_qualification.py, and10 current hash-only dependent manifests. READINESS lists every current/committed preimage and39 affected digest edges. Manifest refresh order:

1. p08-sa1-release-local-20261129/source-manifest.json
2. p08-https-output-category-local-20261029/source/source-manifest.json
3. p08-native-entry-local-20261101/source/source-manifest.json
4. p08-native-entry-local-20261101/source/test-manifest.json
5. p08-key-correction-20261110/source-manifest.json
6. p08-connected-packet-20261110/iq1-source-manifest.json
7. p08-connected-packet-20261110/sq1-source-manifest.json
8. p08-connected-packet-20261110/account-containment-source-manifest.json
9. p08-connected-packet-20261110/account-containment-read-source-manifest.json
10. p08-connected-packet-20261110/vm2-source-manifest.json

All are under evidence/APP-013; the two source/test files are in p08-sa1-release-local-20261129. Update only affected digest leaves, preserving exact allowlists, schemas and VM2's two owning entries. No other backend path, dependency installation, image/archive/source change, release enablement or historical manifest/receipt edit. Existing app source,416image inputs and DISABLED release-binding remain.

## Finite implementation and validation checklist

1. After exact local approval, verify the12preimages, apply the reviewed two source replacements and add regressions in the existing test_qualification.py. Preserve unrelated AGENTS.md and historical renewal artifacts.
2. Exercise both unchanged collector entrypoints with explicitfalse/omitted in all four combinations; both predicates must pass with exactly the existing12CLI/14HTTPS/0SQL/1cache fixture counts and unchanged observation/receipt bindings. No synthetic count is live evidence.
3. For each identity, reject true,null,0,1,strings,lists,objects,missing/wrong email,extra projected fields,nonobject result and command exception. Feed duplicate/malformed JSON through existing strict parsing; prove the same fixed failure/no receipt and no subsequent provider reservation past the failed predicate. Preserve explicitfalse tests and the original rejection of disabled accounts.
4. Feed the actual installed SDK generated-message/Describe/printer output through the collector with inert SDK Get and existing proof ports, verifying omitted/defaultfalse equivalence and true refusal. Document null normalization at the SDK boundary rather than claiming a raw-wire guarantee. No actual credential/configuration/SDK command/provider read.
5. Keep actual one-attempt/interruption/normal+independent-closeout/redaction/credential-isolation tests unchanged and run the existing release/qualification/launch/lifecycle suites and dependent qualifier/native/correction/IQ1/SQ1/CT1/CT2/VM2 regressions. Use the16Python-suite and threeNode-suite mappings already retained in APP013_P08_SA1_R2_RELEASE_COMPLETION_CARD_20261129.md and the R2-A1 validation runner, with pinned Python3.14.2 -I -B. Do not preclaim future pass counts. No browser gate applies to this local Python predicate change; any future browser journey needs its own authority.
6. Refresh the ten current manifests in dependency order; verify current and committed guards without bypasses or changes to validators. Run governance frozen-baseline/consistency,25governance tests, backend baseline/architecture and both whitespace checks before and after. Frozen failure is STOP. Preserve initial failures and explain any correction rather than weakening expectations.
7. Commit a coherent source/manifest closure and local completion handoff. Finish with exact semantics and regression evidence, release DISABLED and no live execution scheduled. Any fresh qualification requires separate readiness, unconsumed source-bound authority and attendance.

Implementation commands reuse the owning local suite runners; no lint/build/app/database/browser work is added because application source, schema and UI are unchanged. The qualification and dependency suites plus baseline/architecture gates are the material validation. Preimplementation witnesses and documentation gates are separate from future implementation proof.

## Alternatives, owners and observable finish

Keeping the existing predicate leaves the documented defaultfalse response unable to pass. Changing the CLI format to inject false would move the same interpretation into the SDK formatter, change the native vector, and conceal its origin. Another live read or account enablement is unnecessary to establish serialization semantics and is excluded. Replacing the SDK transport with raw HTTP would expand scope and still need ProtoJSON interpretation; it is not proposed.

Debynyhan Banks owns the exact predicate amendment, future external authority and acceptance. Implementer owns the bounded local correction, tests and source/manifest proof. Rollback restores all12paths together from8b40ad6 and restores the demonstrated omission refusal. No provider rollback exists. Live later prerequisites, effective build access and BQ2 historical cause remain UNKNOWN; BI1 is consumed and has no repeat authority.

Completed in preparation: canonical/evidence reconciliation, official schema/default/null semantics, current collector/installedSDK witnesses, exact two-line source patch,12path/39edge closure and finite tests. Remaining: exact owner implementation decision; implementer applies/tests/commits only that scope. Next observable result is local collector acceptance of documented defaultfalse with malformed/disabled/wrong-principal refusal preserved. No credentials, live SQL, provider mutations/reads, sign-in, build/deploy, authentication, payment, messages or attendance are authorized here. AUTH_OUTCOME_UNKNOWN; accepted4/8;3A OPEN;R1newlyclosed0/27.

**Explicit prospective prerequisite amendment: exact ServiceAccount projection may omit disabled and use its documented false default; the earlier requirement for explicitfalse changes. No amendment implemented during preparation.** This exact decision is required because AGENTS.md says, “Do not change scope, dependencies, section IDs/counts, acceptance criteria or substantial prerequisites without explicit owner approval BEFORE implementation.” Frozen customer acceptance and counts do not change. No additional scope deviation.
