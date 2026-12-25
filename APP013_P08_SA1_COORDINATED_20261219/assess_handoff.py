"""Estimate TR78 timing offline. No clock, credential, decision or launcher."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = "7621d7cceb5bd3d307fd2c84b5459753ce8485a46184d50d7cf89e1b4955dc87"


def inputs():
    raw = (HERE / "TR78_REVIEW.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != REVIEW:
        raise ValueError("Reviewed timing source changed")
    review = json.loads(raw)

    def read(name, pin):
        value = json.loads((HERE / name).read_bytes())
        canonical = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(canonical).hexdigest() != review[pin]:
            raise ValueError(f"Unexpected timing input {name}")
        return value

    return (review, read("qualification_terms.json", "qualificationTermsSha256"),
            read("build_package.json", "buildPackageSha256"))


def assess(renewal_purge, qualification_wait, qualification_duration, policy_duration,
           build_wait, qualification_record=0, build_record=0):
    """All values are durations in whole seconds. Include entry delay and cleanup."""
    if any(type(v) is not int or v < 0 for v in locals().values()):
        raise ValueError("Use nonnegative whole seconds")
    review, q, package = inputs()
    timing = package["timing"]
    build = package["stages"]["BUILD"]["secondsFromStart"]
    iam = review["advanceIam"]["relativeSeconds"]
    result = {"externalActionAuthorized": False, "scope": "timing estimate only"}
    # The renewal interval is inclusive at 720 and exclusive at cleanupEnd.
    # Match qualification_24.py, including the full entry minute and decision age.
    if not 720 <= renewal_purge < iam["cleanupEnd"]:
        return dict(result, stop="renewal cleanup outside reviewed range")
    approved = renewal_purge + qualification_wait
    recorded = approved + qualification_record
    start = max(renewal_purge + q["minimumGap"], recorded + q["decisionLead"])
    result["qualificationRecordingMarginSeconds"] = q["latestRecording"] - recorded
    if approved <= renewal_purge or start > q["latestStart"]:
        return dict(result, stop="qualification decision timing")
    if start + q["stageOffsets"]["cutoff"] - 1 > approved + q["maxAgeAtEntry"]:
        return dict(result, stop="qualification decision stale during entry")
    if not 0 < qualification_duration < q["stageOffsets"]["purgeEnd"]:
        return dict(result, stop="qualification duration outside cleanup window")
    # Policy duration includes the separate decision and all verification.
    ready = start + qualification_duration + policy_duration
    result.update(qualificationStart=start, policyReady=ready)
    approved = ready + build_wait
    recorded = approved + build_record
    # Mirror build_timing.interval. No sliding the anchor or borrowing from cleanup.
    first = max(build["start"], recorded + timing["decisionLead"])
    limit = build["cutoff"] - timing["submissionReserve"]
    last = min(first + timing["entrySeconds"], approved + timing["maxDecisionAge"] + 1, limit)
    result.update(buildEntrySeconds=max(0, last - first),
                   fullBuildEntryMarginSeconds=limit - timing["entrySeconds"] - first)
    if last <= first:
        return dict(result, stop="build decision expired or submission reserve exhausted")
    if last - first < timing["entrySeconds"]:
        return dict(result, stop="only a partial build entry window fits")
    return dict(result, stop=None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name, help_text in [
        ("renewal-purge", "elapsed from credential start through renewal cleanup"),
        ("qualification-wait", "time from renewal cleanup to qualification decision"),
        ("qualification-duration", "elapsed from scheduled entry through verified purge"),
        ("policy-duration", "all post-purge policy, access, cleanup and cost review"),
        ("build-wait", "time from review completion to build decision"),
        ("qualification-record", "delay recording qualification approval"),
        ("build-record", "delay recording build approval"),
    ]:
        parser.add_argument("--" + name, type=int, required=True, help=help_text + " (seconds)")
    result = assess(**vars(parser.parse_args()))
    print(json.dumps(result, indent=2))
    raise SystemExit(int(result["stop"] is not None))
