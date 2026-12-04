# IT1-R2 one-write renewal verified locally

APP-013 / 3A / P08 / SA1. Backend f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed. Renewal proposal 9c8857d and exact local decision d67b069.

The prepared operator checks the existing custom role against the original IT1-R1 creation receipt, reads the pinned service account and effective permissions, and can replace only that prior grant's unique, already-expired condition. It requires matching version-3 policy reads and etags before a single write, then validates role and policy readback and the company account's effective permission flags after the previously reviewed propagation interval. The operator refuses stale or ambiguous policy, grant, or role state. The existing role is reused, with zero role-write vectors.

All 15 synthetic transaction cases passed, plus the active-condition refusal and the full synthetic bound-entry, replay-refusal and independent purge checks. Tests exercised the nine-request ledger, exact one-write envelope, semantic preservation and stop paths. 31 source files and 882 SDK pins matched. Governance baseline, consistency and 25 governance tests passed. No provider call or real credential read was exercised. No backend source changed.

Current live role, policy, credentials and effective permissions remain UNKNOWN. No live operation identifier, time or approval is bound. The next session needs fresh owner availability and exact credential coverage before an IAM renewal review. The later renewal, qualification and Build each require separate exact authority. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8, 3A open. No scope deviation.
