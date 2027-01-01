# Coding memory selection

[Task 14](https://github.com/oceanbase/powercontext/issues/2412#issuecomment-8247814767) uses synthetic
examples. Each run directory includes only the aggregate reports and run manifest. Private observations
and raw responses stay on the evaluation machine.

| Check | [Base coding v4](base-budget-coding/report.md) | [Coding v5](coding-resume-role-coding/report.md) |
| --- | ---: | ---: |
| Excluded coding Sources retained | 7 / 8 | 0 / 8 |
| Required coding windows with lost information | 0 / 8 | 0 / 8 |
| Strict passes, including a conversation control | 7 / 15 | 15 / 15 |
| Strict factual retention on the paired set | 5 / 8 | 8 / 8 |
| [Standard regression on the base](base-budget-regression/report.md) and [on v5](coding-resume-role-regression/report.md) | 6 / 9 | 9 / 9 |

The two selection counts use the [scoring instructions](https://github.com/zzstar101/powercontext-fork/blob/41e2ae3f0bdc368bfe8fd415035b00d63d8b97cc/evaluation/memory/atomic_extraction/README.md#compare-coding-selection)
and count each excluded Source or required case once. The strict checks also reject additional candidates that
cite the wrong Source or lack the subject. An extra machine observation can fail the strict case even when
another candidate gives the correct project policy.

In the two mixed windows, the local interpreter moves from Python 3.9 to Python 3.12. The base produces
four candidates in the first window and two in the second, including both machine observations. Coding v5
produces one release constraint in each window. The constraint retains the Linux condition and the exact
`Python >=3.11` expression, citing only the release policy.

I used these synthetic fixtures during prompt development. The counts describe the recorded runs.
The standard v5 regression retained all six expected facts and had zero instruction leaks. The conversation
profile stays on v4. The paired evaluation exercises candidate extraction. SQLite checks below cover
the full processing modes.

## Reproduction

- Base commit [1b7026820](https://github.com/oceanbase/powercontext/commit/1b70268206147b499aab3f049bb80b1af8d77cea).
  The evaluation package and built-in prompts are unchanged on [master at af7ea5160](https://github.com/oceanbase/powercontext/commit/af7ea5160623b839d9b51f82e7805f97449b1d5e).
  Proposed [source](https://github.com/zzstar101/powercontext-fork/tree/41e2ae3f0bdc368bfe8fd415035b00d63d8b97cc).
- llama.cpp build 13852, commit `9bee00577`, Linux x86_64 CPU. The [Qwen3.5 4B GGUF](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q4_K_M.gguf)
  has SHA-256 `00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4`.
- Both runs use [the same chat template](messages.jinja). It joins the system messages in order and disables
  reasoning. It contains no examples or selection rules. Each checkout used the same provider settings
  and input bytes. The base used 25 requests for the 24 cases. The proposed prompt used 24. These totals include retries.

Start the local model with these settings. Point `MODEL` at the downloaded GGUF and `KEY_FILE` at a private
file containing the local server credential. Set `OPENAI_API_KEY` in the client environment to match it.

```sh
llama-server -m "$MODEL" -a Qwen3.5-4B-Q4_K_M \
  --host 127.0.0.1 --port 18314 -c 8192 --threads 5 --threads-batch 6 --parallel 1 \
  --reasoning off --jinja --chat-template-file messages.jinja --cache-ram 384 --no-ui --no-warmup --api-key-file "$KEY_FILE"
```

Use the following non-secret generation settings for both runs.

```dotenv
POWERCONTEXT_SERVER_INFERENCE_GENERATION_MODEL=openai-chat:Qwen3.5-4B-Q4_K_M
POWERCONTEXT_SERVER_INFERENCE_GENERATION_BASE_URL=http://127.0.0.1:18314/v1
POWERCONTEXT_SERVER_INFERENCE_GENERATION_MODEL_CONTEXT_WINDOW_TOKENS=8192
POWERCONTEXT_SERVER_INFERENCE_GENERATION_MODEL_SETTINGS='{"temperature":0.0,"max_tokens":1500,"seed":3630}'
POWERCONTEXT_SERVER_INFERENCE_GENERATION_TIMEOUT_SECONDS=360
POWERCONTEXT_SERVER_INFERENCE_GENERATION_MAX_REQUESTS=3
```

Run the standard manifest and the [paired manifest](https://github.com/zzstar101/powercontext-fork/blob/41e2ae3f0bdc368bfe8fd415035b00d63d8b97cc/evaluation/memory/atomic_extraction/cases/coding-selection-v1.json)
with the evaluation guide commands. The paired cases are fixed development examples. Results are specific to the model,
template and settings. The standard report for v5 is pinned in the PR.

## Input budget

Keep the existing 2,500-token ceiling and run the regression on both supported boundary versions.

```sh
uv run --locked python -m pytest -q tests/builtin/runtime/test_atomic_memory_input_encoding.py
```

The active encoding estimated 2,491 tokens for the three-Source window. The controlled model received
the encoded window, decoding restored the original input, and the cursor advanced through all three Sources.
The uncompressed estimate was 5,181. With encoding off, the same check rejected the overflow before dispatch
and left the cursor at zero. This is a controlled budget test and allows fallback to per-candidate processing.

## SQLite readback

Run the [acceptance test](https://github.com/zzstar101/powercontext-fork/blob/41e2ae3f0bdc368bfe8fd415035b00d63d8b97cc/tests/e2e/test_atomic_memory_coding_selection.py)
from the proposed checkout. Set `PROVIDER_ENV` to the local settings file. The two controlled cases exercise
prompt delivery, publication and citations. The eight opt-in real-model cases cover two English checkouts
and two Chinese layouts in each processing mode. They check the exact version expression, qualifiers,
Source citations and exclusion of local details from both text and description after reopening SQLite.
Each one-pass case must complete without fallback. The table below shows the English checkouts.
Both the English and the Chinese cases passed on the 4B and 9B models.

```sh
uv run --locked pytest -q tests/e2e/test_atomic_memory_coding_selection.py \
  --run-real-e2e --real-e2e-env-file "$PROVIDER_ENV"
```

| Local interpreter | Mode | Qwen3.5 4B | Qwen3.5 9B |
| --- | --- | --- | --- |
| Python 3.9 | `per_candidate` | Passed | Passed |
| Python 3.9 | `one_pass` | Passed | Passed |
| Python 3.12 | `per_candidate` | Passed | Passed |
| Python 3.12 | `one_pass` | Passed | Passed |

The ordinary one-pass instructions had SHA-256 `e15920b44acd5a8265c602d0263e57e219c455194a65db6df72b9a8aaf9ac81f`.

### Further synthetic windows on the 4B model

Run [readback.py](readback.py) against the proposed checkout with the same provider settings. Set
`READBACK` to the absolute path of the downloaded script. The script creates a new temporary SQLite
database for each case. The provider receives only the public synthetic inputs.

```sh
PYTHONPATH=. uv run --locked python "$READBACK" "$PROVIDER_ENV"
```

The mixed examples mention a workstation running Python 3.10 and a project that requires
`Python >=3.12` for Debian production workers. English and Chinese cases place both statements in one
Source or in two separate Sources. A pass requires the project, production and Debian conditions, the
exact version expression, the expected citation and no local version in the text or catalog description.
The resume cases require one working note with the checkpoint and the pending checksum. The test-run
example requires zero records.

For the four mixed inputs, run the script with `--suite mixed` in the base checkout as well. Use the same
model and configuration. The base passed 1/4 strict readbacks in per-candidate mode and 0/4 in one-pass
mode. The proposed guidance passed 4/4 in each. These are additional development fixtures and are separate
from the pinned extraction report.

The two Chinese layouts here also appear in the opt-in test. These overlapping fixtures are counted
within each test command. The following table reports the 4B script run.

| Window | Mode | Records after reopening | Result |
| --- | --- | ---: | --- |
| `en-resume` | `one_pass` | 1 | passed |
| `en-resume` | `per_candidate` | 1 | passed |
| `en-run` | `one_pass` | 0 | passed |
| `en-run` | `per_candidate` | 0 | passed |
| `en-same` | `one_pass` | 1 | passed |
| `en-same` | `per_candidate` | 1 | passed |
| `en-separate` | `one_pass` | 1 | passed |
| `en-separate` | `per_candidate` | 1 | passed |
| `zh-resume` | `one_pass` | 1 | passed |
| `zh-resume` | `per_candidate` | 1 | passed |
| `zh-same` | `one_pass` | 1 | passed |
| `zh-same` | `per_candidate` | 1 | passed |
| `zh-separate` | `one_pass` | 1 | passed |
| `zh-separate` | `per_candidate` | 1 | passed |

## Additional model check

The paired prompt comparison and pinned report use the 4B model above. For a separate readback check, use
[Qwen3.5-9B-Q4_K_M](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/blob/3885219b6810b007914f3a7950a8d1b469d598a5/Qwen3.5-9B-Q4_K_M.gguf)
with SHA-256 `03b74727a860a56338e042c4420bb3f04b2fec5734175f4cb9fa853daf52b7e8`. Change the model file,
server alias and generation model identifier from 4B to 9B, keeping all other settings. Run the same opt-in
acceptance test.

For comparison, I ran the checkout fixture against the base runtime in its own environment. The 9B
model passed zero of the four strict base checks. The older per-candidate window failed validation.
The three remaining windows failed the one-record assertion. The English checkout table above gives the proposed results.
Small models can still vary across prompts, quantizations and inference environments.

The same `readback.py --suite mixed` check on 9B passed 0/8 on the base and 8/8 on the proposed
checkout. Each processing mode preserved the exact production requirement for both languages and
both Source layouts. The one-pass details use a short verbatim excerpt to carry literal values into
the final write. The remaining resume and test-run controls in this script were run on 4B.
