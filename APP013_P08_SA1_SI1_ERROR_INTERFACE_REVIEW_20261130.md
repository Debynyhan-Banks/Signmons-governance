# SI1 error-interface inspection — no supported service-agent classifier

APP-013 / 3A / P08. Backend a46a25f9cb98051fc13bd4890886f747a00c4b11; SI1 completion c9dc68f. This completes the authorized local source inspection following SI1. No SDK execution, credentials, cache, provider reads or mutations occurred.

## Findings

1. `transport.py:356–403`, owned_process, bounds combined output and retains only stdout. It discards stderr and maps nonzero return or the final deadline predicate to PROCESS_UNCONFIRMED. SI1's failure cannot be retrospectively separated using retained evidence.
2. `qualification_launch.py:508–548` has existing transient stderr classifiers, but billing_diagnostic is restricted to the exact billing-project command and sql_diagnostic to explicit SQL capabilities/vectors. Neither supports service-account describe. Reusing either by bypassing its vector guard is unacceptable.
3. Installed SDK `core/log.py:45–52,622–645,1314` maps verbosity none above CRITICAL, applies it to the stderr handler, and uses logging.error for errors. `calliope/exceptions.py:672–688` emits known errors with log.error. SI1's --verbosity=none suppresses this normal error path. Capturing stderr alone would therefore not establish an informative category.
4. Installed SDK `api_lib/util/exceptions.py:572–597,680–704` can replace numeric HTTP descriptions with resource-specific prose and additional detail. The billing classifier's exact HTTPError grammar cannot be assumed to match this command. No account identifiers or prose should be persisted in a new receipt.
5. Installed `surface/iam/service_accounts/describe.py:34–42` explicitly documents PERMISSION_DENIED for both nonexistent and inaccessible accounts. A future denial observation must preserve that ambiguity, not authorize creation, enabling or IAM changes.

These are source-inspection findings, not a fresh live diagnosis. SI1 remains consumed; its cause remains UNKNOWN. No synthetic or historical result is substituted for provider evidence.

## Smallest defensible next boundary

There is no supported existing service-agent error classifier to execute unchanged. Do not repeat SI1 or widen billing/SQL guards. A useful follow-up requires a narrowly reviewed service-agent-specific observation contract: an exact command with error verbosity, bounded transient stderr processing, finite unknown-preserving categories, and unchanged project-number hash derivation. Before seeking external approval, the implementer must demonstrate the installed SDK's actual formatting through inert fixtures at the same process boundary and define exact source/files, deadline, cleanup and retention behavior. If that cannot yield a stable category, report the limitation rather than adding a generic diagnostic subsystem. Error text alone may still be unable to distinguish absence from access denial.

This document authorizes no implementation extension or external action. A material prerequisite correction must have an exact local change card and owner decision before implementation; provider reads/SDK refresh require a separate exact approval after preparation. No attendance is needed for this local review. Current blocker: missing supported service-agent diagnostic interface; implementer owns the concrete bounded correction proposal, owner retains scope/external/acceptance decisions.

Completed: current pointer/evidence reconciliation, existing process/classifier/SDK inspection, finite limitation and next-boundary record. Remaining: a reviewable narrow correction, its local proof, then separately authorized observation only if justified. Release DISABLED; AUTH_OUTCOME_UNKNOWN; accepted 4/8; 3A OPEN; R1 newly closed 0/27. No scope deviation.

## Inspected source hashes

- `/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery/evidence/APP-013/p08-sa1-release-local-20261129/transport.py`: `870d0e87b74d16dbbbe556e8858406f87611f170928609fec5cc15a3f6d9cdae`
- `/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery/evidence/APP-013/p08-https-output-category-local-20261029/source/qualification_launch.py`: `80418916046e92f793e6109c7b7ece0da254c4b13663d02ef7c463d8c23380e5`
- `/opt/homebrew/Caskroom/gcloud-cli/583.0.0/google-cloud-sdk/lib/googlecloudsdk/core/log.py`: `b503b94fbc53943de0ec4a7ca93bc02fa764d35553f658a92e93a38fd4427b3e`
- `/opt/homebrew/Caskroom/gcloud-cli/583.0.0/google-cloud-sdk/lib/googlecloudsdk/calliope/exceptions.py`: `5e6ed013f00dac280a379e5ee99adc2b02ba2b0ff3dd7c98073b603378113673`
- `/opt/homebrew/Caskroom/gcloud-cli/583.0.0/google-cloud-sdk/lib/googlecloudsdk/api_lib/util/exceptions.py`: `a1c6b6d13f7e0a4501a1163a744e0ab5fe696a223059af6a4015c65026519d06`
- `/opt/homebrew/Caskroom/gcloud-cli/583.0.0/google-cloud-sdk/lib/surface/iam/service_accounts/describe.py`: `e44a2fa74029ddf2205212c4ae5242abb396926389d01e7df0b7dc84c2ad9e97`
