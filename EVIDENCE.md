# Two passing CI reports, one matching release

[Interactive replay](https://rsc-medlong-read-rsc-memory.static.hf.space/#ci) · [Machine-readable receipt](receipt.json) · [Pilot request (public)](https://github.com/sabahattinturkoglu2030-blip/rsc-memory-demo/issues/new?template=pilot.yml)

**Question.** Can a stale report with exactly the same passing test names support an approval for a different commit?

**Observed answer.** Not in this case. With RSC Devir 1.21 RC1 on Windows, the earlier ZIP was rejected for the planned run. The matching ZIP passed the source and test checks. Only the decision that received new approval was eligible for a fresh handoff.

## Sources

Both reports came from the public [dorny/test-reporter workflow](https://github.com/dorny/test-reporter/blob/41e9d36e4ae3c9f77b2f050642c46188749d76a1/.github/workflows/ci.yml). We did not trigger these runs or re-execute the tests. The project is not a customer or sponsor of this experiment.

| Report | Earlier run | Planned run |
| --- | --- | --- |
| GitHub Actions | [52128224421](https://github.com/dorny/test-reporter/actions/runs/52128224421) | [52128264761](https://github.com/dorny/test-reporter/actions/runs/52128264761) |
| Commit | `93296905` | `41e9d36e` |
| Artifact | [17982739067](https://api.github.com/repos/dorny/test-reporter/actions/runs/52128224421/artifacts) | [17983023785](https://api.github.com/repos/dorny/test-reporter/actions/runs/52128264761/artifacts) |
| JUnit test cases | 234 passed | 234 passed |
| ZIP bytes | 5,105 | 5,123 |
| Submitted for the planned run | Rejected | Accepted |

The two XML files list the same test identities. "Same scope" refers to suite, class, test name and repetition count, not matching code coverage. The run IDs, commit IDs, artifact IDs and file digests differ.

## What we checked

1. We used the earlier XML as a baseline for the expected test list. We created two fictional decisions referencing it, plus an unrelated control.
2. We pinned the repository, workflow, expected commit, run and artifact name. Both dependent decisions went on hold. Offering the earlier ZIP left the plan open.
3. We supplied the correct archive directly and, in a separate trial, retrieved it with explicit consent through [nightly.link](https://nightly.link/). The expected digest came from GitHub, not the relay. After one DNS failure the test operator reopened the same ledger and retried the pending plan.
4. Both delivery paths produced the same ZIP and XML digests. The integration test simulated explicit reapproval of `KR-010` only. `KR-011` stayed pending. The unrelated decision was unchanged. The old handoff no longer matched the current record.
5. The desktop and the packaged MCP client returned the same evidence receipt. This does not recall copies already exported or force an external agent to consult the latest state.

## Inspect the record

Open [receipt.json](receipt.json). Compare each `zip_sha256` with the corresponding GitHub artifact's `digest` after removing `sha256:`. With both original archives available, you can also check their contents using Python 3.10+:

```sh
python verify_ci.py earlier.zip planned.zip
```

This offline script checks the two local archives against the published record. It does not call a model or verify RSC's internal implementation. ZIPs must be original, not re-compressed. GitHub artifacts can expire; downloads may require a GitHub account. The archives are not bundled here.

## Limits

One workflow, two reports, simulated business decisions. Not an independent benchmark, measured productivity gain, signed build attestation or proof that the workflow actually tested the intended code. The browser only replays outcomes. There is no connection to a live customer system. This check is separate from the [108 recorded model responses](README.md#recorded-model-experiment-separate-from-the-ci-replay).
