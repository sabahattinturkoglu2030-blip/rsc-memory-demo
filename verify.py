"""Recompute the published RSC Memory demo counts. Standard library only."""

import hashlib
import json
from collections import Counter
from pathlib import Path

DIGEST = "6b43ba1d2e28c07cb98305299c3de764669a52d4eec20833e6764c2308f435f3"
MODELS = ("gemma3:1b", "llama3.2:1b", "qwen2.5:3b")
ARMS = ("full", "rag", "rsc")
# Fixed synthetic question key. Each snapshot has two candidate decisions.
KEY = {
    "release:": "both", "release:0": "second", "release:1": "neither",
    "release:2": "first", "session:0": "first", "session:1": "second",
    "session:2": "both", "time:0": "both", "time:1": "second",
    "time:2": "second", "time:3": "both", "time:4": "first",
}
SETS = {"first": {0}, "second": {1}, "neither": set(), "both": {0, 1}}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def summarize(data):
    expected = {(m, k, a) for m in MODELS for k in KEY for a in ARMS}
    schedule = [tuple(job) for job in data["schedule"]]
    require(set(schedule) == expected and len(schedule) == len(expected), "Schedule mismatch")
    rows = data["runs"]
    require(set(rows) == set(MODELS), "Unexpected models")
    results = {a: Counter() for a in ARMS}
    choices = {m: Counter() for m in MODELS}
    for key, answer in KEY.items():
        decisions = data["views"][key]["decisions"]
        require(len(decisions) == 2, "Wrong number of decision candidates")
        allowed = {i for i, decision in enumerate(decisions) if decision["allowed"]}
        require(allowed == SETS[answer], f"Recorded permissions disagree with key: {key}")
        for model in MODELS:
            require(set(rows[model]) == set(KEY), "Unexpected snapshot")
            require(set(rows[model][key]) == set(ARMS), "Unexpected arm")
            for arm in ARMS:
                row = rows[model][key][arm]
                tag = f"{model}/{key}/{arm}"
                require((row["model"], row["key"], row["arm"]) == (model, key, arm), tag)
                require(row["expected"] == answer, tag)
                result = results[arm]
                result["n"] += 1
                if "error" in row:
                    result["errors"] += 1
                    continue
                choices[model][row["choice"]] += 1
                chosen = SETS[row["choice"]]
                # A veto can remove a proposal, but cannot add a missing one.
                kept = chosen & allowed
                raw_ok, filtered_ok = chosen == SETS[answer], kept == SETS[answer]
                check = row["export_check"]
                require(SETS[check["choice"]] == kept, tag)
                require(row["correct"] is raw_ok and check["correct"] is filtered_ok, tag)
                for field, indices in (("blocked", chosen - allowed), ("missed", allowed - chosen)):
                    require(check[field] == [decisions[i]["id"] for i in sorted(indices)], tag)
                result["raw"] += raw_ok
                result["filtered"] += filtered_ok
                result["rescued"] += filtered_ok and not raw_ok
                result["regressed"] += raw_ok and not filtered_ok
                result["input"] += row["input_tokens"]
                result["output"] += row["output_tokens"]
    return results, choices


def main():
    blob = Path(__file__).with_name("recordings.json").read_bytes()
    require(hashlib.sha256(blob).hexdigest() == DIGEST, "Unexpected recording file")
    results, choices = summarize(json.loads(blob))
    print("context     calls   raw  filtered   rescued  regressed  errors    input   output")
    for arm, r in list(results.items()) + [("total", sum(results.values(), Counter()))]:
        print(f"{arm:<10} {r['n']:>6} {r['raw']:>5} {r['filtered']:>9} {r['rescued']:>9}"
              f" {r['regressed']:>10} {r['errors']:>7} {r['input']:>8} {r['output']:>8}")
    for model, dist in choices.items():
        print(model, dict(dist))
    print("Recorded permissions alone match all 12 fixture keys. No live inference was run.")


if __name__ == "__main__":
    main()
