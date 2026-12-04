# BQ9 registry boundary review

APP-013 / 3A / P08 / SA1. Live BQ9 result and local cleanup at 654c0d0, backend 64c506e. The prior IT1-R1 result separately verified the company user's effective getAccessToken permission and exact conditional Build account binding. The binding expires at 9:20 a.m. Eastern.

BQ9 reserved four owner permission checks followed by five calls to registry_metadata. BuildQualification.collect calls registry metadata only after the permissions loop succeeds, so the run progressed past the BQ8 identity-permission boundary. The fixed recorded sequence ends at the public image metadata path. The collector retained QUALIFICATION_UNCONFIRMED and no receipt. It did not retain which image, exchange step, HTTP outcome or validation error caused the stop. The current evidence does not distinguish a network failure, redirect/refusal, or a registry-response validation difference.

Before another live qualification, finish the separately proposed exact local Artifact Registry IAM version correction at e0af6b1. Separately review a narrow registry diagnostic or fixed failure-category projection for the existing pinned metadata exchange. It should distinguish image and exchange step with bounded fixed categories, preserve the existing transient token, response and challenge handling, and leave any redirect expansion or new request outside this review. Obtain the applicable local and external approvals. A completed receipt and current credential horizon are still required for Build.

BQ9 is consumed and its root absence is verified. Today's planned Build and associated credential opening are held. Owner availability for further live work can be released. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8, 3A open. No scope deviation.
