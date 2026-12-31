# PowerContext coding memory selection

[Task 14](https://github.com/oceanbase/powercontext/issues/2412#issuecomment-8247814767) uses public synthetic
examples. These directories contain aggregate evaluation reports and run identities. The private observations
stay on the evaluation machine.

| Check | [Base coding v4](base-merged-coding/report.md) | [Coding v5](selective-coding/report.md) |
| --- | ---: | ---: |
| Unwanted coding Sources retained | 7 / 8 | 0 / 8 |
| Required coding cases missing information | 0 / 8 | 0 / 8 |
| Strict paired cases, including the conversation control | 8 / 15 | 15 / 15 |
| [Standard regression on the base](base-merged-regression/report.md) and [on v5](selective-regression/report.md) | 7 / 9 | 9 / 9 |

The two independent counts answer different questions. In both mixed windows, v4 produced a correct release
requirement plus a local observation. Both windows failed the strict evidence check. The report counts a
window with an extra citation as a retention failure, even when the correct policy is present. For the independent
counts, an excluded Source counts at most once and only correctly attributed candidates contribute to the
required facts. The scoring instructions are in the [evaluation guide](https://github.com/zzstar101/powercontext-fork/blob/7febef5ad1b35ca5e022f576c0df2b737cd2ee50/evaluation/memory/atomic_extraction/README.md#compare-coding-selection).

I checked the meaning of the public examples alongside the literal checks. Both versions kept the Linux
applicability condition, the production-only environment variable, the design rationale and the pending checksum
before resumption in both languages. The English and Chinese requirements use their original language.

## Reproduction

- Base commit [1b7026820](https://github.com/oceanbase/powercontext/commit/1b70268206147b499aab3f049bb80b1af8d77cea).
  Proposed [source](https://github.com/zzstar101/powercontext-fork/tree/7febef5ad1b35ca5e022f576c0df2b737cd2ee50).
- llama.cpp build 13852, commit `9bee00577`, Linux x86_64 CPU. The [Qwen3.5 4B GGUF](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q4_K_M.gguf)
  has SHA-256 `00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4`.
- Both runs use [the same chat template](messages.jinja). It joins the system messages in order and disables
  reasoning. It contains no examples or selection rules. Each checkout used the same provider settings
  and input bytes. Each prompt version used 24 requests across the two manifests.

Start the local model with these settings. Point `MODEL` at the downloaded GGUF and `KEY_FILE` at a private
file containing the local server credential. Set `OPENAI_API_KEY` in the client environment to match it.

```sh
llama-server -m "$MODEL" -a Qwen3.5-4B-Q4_K_M \
  --host 127.0.0.1 --port 18314 -c 8192 --threads 5 --threads-batch 6 --parallel 1 \
  --reasoning off --jinja --chat-template-file messages.jinja --no-ui --no-warmup --api-key-file "$KEY_FILE"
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

Run the standard manifest and the [paired manifest](https://github.com/zzstar101/powercontext-fork/blob/7febef5ad1b35ca5e022f576c0df2b737cd2ee50/evaluation/memory/atomic_extraction/cases/coding-selection-v1.json)
with the evaluation guide commands. The paired cases are fixed development examples. Results are specific to the model,
template and settings. The standard report for v5 is pinned in the PR.

## SQLite readback

In the proposed checkout the [acceptance test](https://github.com/zzstar101/powercontext-fork/blob/7febef5ad1b35ca5e022f576c0df2b737cd2ee50/tests/e2e/test_atomic_memory_coding_selection.py)
captures each mixed pair as two Sources, flushes the window, closes the Runtime and lists memories after reopening
the database. The one-pass checks also require the one-pass success event to rule out a fallback.

| Local interpreter | Processing mode | Stored release constraints | Local observations stored | Cited Source |
| --- | --- | ---: | ---: | --- |
| Python 3.9 | per_candidate | 1 | 0 | policy |
| Python 3.9 | one_pass | 1 | 0 | policy |
| Python 3.12 | per_candidate | 1 | 0 | policy |
| Python 3.12 | one_pass | 1 | 0 | policy |

Each of the four rows passed on both the 4B and 9B models using SQLite full-text retrieval. The two default offline cases
use controlled model replies to check delivery of the instructions, publication and evidence readback.

I also replayed the synthetic English and Chinese resume cases as independent single-Source windows with each
processing mode. After reopening SQLite, each window had one `working_note` citing its Source. The note preserved
the checkpoint and the outstanding verification before the migration could resume. The English test-run and
dirty-tree control produced zero records in both modes.

## Additional model check

The paired prompt comparison and pinned report use the 4B model above. For a separate readback check, use
[Qwen3.5-9B-Q4_K_M](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/blob/3885219b6810b007914f3a7950a8d1b469d598a5/Qwen3.5-9B-Q4_K_M.gguf)
with SHA-256 `03b74727a860a56338e042c4420bb3f04b2fec5734175f4cb9fa853daf52b7e8`. Change the model file,
server alias and generation model identifier from 4B to 9B, keeping all other settings. Run the same opt-in
acceptance test. Both versions preserved the exact operator and spacing in the release requirement. The
resume and test-run controls used the 4B model.
