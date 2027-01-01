# Supplemental bilingual SQLite checks

A separate set of eight [synthetic windows](cases.json) tests how the guidance in [Task 14](https://github.com/oceanbase/powercontext/pull/3710) transfers to missing tools, local paths, runtime versions and one-off test results. Each window contains a required project fact and a temporary observation. These inputs were fixed after the proposed commit was published and before this run. They are separate from the PR's pinned extraction evaluation and from the [reviewer's examples](https://github.com/oceanbase/powercontext/pull/3710#pullrequestreview-6584429832).

**The results vary by processing mode.** On these inputs, one-pass kept all eight requirements on both models. It retained one extra test result on 4B and two on 9B. Per-candidate saved fewer unwanted observations, but also dropped required project information. This was most pronounced on 4B.

| Model | Checkout | Mode | Completed | Kept requirement | Kept unwanted observation | Strict pass | Empty result |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 4B | Base | `one_pass` | 8/8 | 8/8 | 8/8 | 0/8 | 0 |
| 4B | Base | `per_candidate` | 8/8 | 7/8 | 7/8 | 1/8 | 0 |
| 4B | Proposed | `one_pass` | 8/8 | 8/8 | 1/8 | 7/8 | 0 |
| 4B | Proposed | `per_candidate` | 7/8 | 1/7 | 1/7 | 1/7 | 5 |
| 9B | Base | `one_pass` | 8/8 | 8/8 | 7/8 | 1/8 | 0 |
| 9B | Base | `per_candidate` | 7/8 | 7/7 | 5/7 | 2/7 | 0 |
| 9B | Proposed | `one_pass` | 8/8 | 8/8 | 2/8 | 6/8 | 0 |
| 9B | Proposed | `per_candidate` | 6/8 | 5/6 | 0/6 | 5/6 | 1 |

A completed window reached flush and SQLite readback in the requested mode. Quality fractions use **only completed windows**. Empty results lose the required fact. The two retention columns are independent. A strict pass requires one correctly cited artifact with the subject and exact technical values and no excluded detail. Reviewing the persisted fields against the [expected meaning](notes.md) agreed with the automatic indicators on all 60 completed windows. The [per-window counts](results.json) contain no generated text.

## Matched inputs and incomplete cases

- All one-pass runs completed directly. The extra observations on the proposed version came from w02 on both models and w07 on 9B. The w07 result had been clean on the 9B base.
- On seven per-candidate windows completed by both 4B checkouts, requirement retention fell from 6/7 to 1/7 and unwanted retention fell from 6/7 to 1/7. Five proposed windows completed empty. The proposed w06 output failed validation.
- On five per-candidate windows completed by both 9B checkouts, requirement retention fell from 5/5 to 4/5 and unwanted retention fell from 3/5 to 0/5. The base w05 output failed validation. The proposed w02 and w03 timed out.

A single run per input does not estimate production frequency. These results provide no basis for assuming a universal improvement in per-candidate retention.

## Reproduction

1. Use the [model settings, server flags and template](../README.md#reproduction) from the parent directory. Use the specified Qwen3.5 GGUF files separately, preserving the seed, temperature, 360-second timeout, 1,500 output token limit and three-request allowance. The runs used a fresh local model process per checkout and model.
2. Prepare clean checkouts of [the base](https://github.com/oceanbase/powercontext/commit/1b70268206147b499aab3f049bb80b1af8d77cea) and [the proposed change](https://github.com/zzstar101/powercontext-fork/commit/41e2ae3f0bdc368bfe8fd415035b00d63d8b97cc). Install their locked environments. Use an absolute path in `SUPPLEMENT` for this directory and `PROVIDER_ENV` for the local provider settings. Keep the credential in the client environment.
3. Verify the [frozen protocol](protocol.md), script and input hashes in this directory with `sha256sum -c locked.sha256`. From each checkout run the command below with a new absolute `OUTPUT` directory for each model and checkout.

```sh
PYTHONPATH=src:. uv run --locked python "$SUPPLEMENT/replay.py" "$PROVIDER_ENV" "$OUTPUT"
```

The script creates a fresh SQLite database per window, checks the cursor, closes and reopens the runtime, and records counts and instruction hashes. Its default output contains no generated text. For private semantic inspection use an isolated directory outside version control with restrictive permissions and add `--private`. Keep those files local.
