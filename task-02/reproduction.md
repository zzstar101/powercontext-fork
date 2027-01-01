# Repeating the live Pi check

Use PR head `196501ddc` with the locked Python and Pi dependencies, Node 22.19.0, Pi 0.82.1, a local llama.cpp b13852 binary and [Qwen3.5-4B-Q4_K_M GGUF weights](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q4_K_M.gguf). Allocate private loopback ports, a blank workspace, an empty home, separate Pi agent and session directories and a fresh file-backed SQLite database. Use test-only authentication. Keep all prompts synthetic.

## Local provider

Set `GGUF` to the existing model file and `PORT` to an unused private port. Run a single CPU slot at low priority.

```sh
nice -n 15 llama-server --model "$GGUF" --alias qwen35-4b-local \
  --host 127.0.0.1 --port "$PORT" --offline --no-agent --no-webui --no-mmproj \
  --threads 3 --threads-batch 3 --threads-http 2 --parallel 1 --gpu-layers 0 \
  --ctx-size 8192 --batch-size 128 --ubatch-size 128 --load-mode mmap \
  --no-repack --fit off --no-warmup --cache-ram 0 --ctx-checkpoints 0 \
  --poll 0 --poll-batch 0 --reasoning off --temp 0 --seed 91 --metrics
```

Configure a single custom Pi provider in the isolated agent's `models.json`. Use `openai-completions`, the loopback model server's `/v1` URL, a dummy key, the alias above, 8,192 context tokens and 96 maximum output tokens. Enable streaming usage and select `max_tokens`. Disable store, the developer role and reasoning effort in `compat`.

## Server and Pi

- Use Uvicorn to serve the checkout's `create_server_app` on the second port. Configure `BearerAuthConfig` with an ephemeral token, SQLite, `artifact_processing_families=("memory",)`, no schedule, `atomic_memory_processing_mode="one_pass"` and `MetricsConfig(enabled=False)`. The latter keeps periodic probes out of the counts. Separate the startup probe from the turn measurements.
- Use `openai-chat:qwen35-4b-local` for Server generation with that same local base URL, a dummy provider header, 8,192 context tokens, temperature zero, a 512-token cap, a 360-second generation timeout and nonstreaming Server generation. The default per-candidate request used two leading system messages, which the stock GGUF chat template rejected during calibration. The built-in one-pass mode worked with the stock template.
- Create one empty Scope and set the Pi plugin's base URL, temporary authorization and Scope ID explicitly. Enable prompt capture and recall. Leave `POWERCONTEXT_PI_FLUSH_ON_CAPTURE=false`. Disable automatic compaction and retries. Set `PI_OFFLINE=1`, isolate `PI_CODING_AGENT_DIR` and choose file-backed sessions. Start Pi in RPC mode with `--thinking off --no-tools --no-extensions --no-context-files --no-skills --no-prompt-templates --no-themes --no-approve`. Load the checkout's `extensions/powercontext.ts` using `-e`. Use a short system instruction for concise answers about fictional release dates.

## Checks

1. Give A a routine Wednesday date and a newly randomized release label. Run `/pc capture pause` twice and check status. Submit B as a tentative alternative date asking for the label without including it. Search for the topic while paused. Run `/pc capture resume` twice. Submit C as a confirmed new date. Serialize RPC commands, await each normal turn's `agent_settled` and wait for Server processing to finish before proceeding.
2. Observe Pi's documented `before_provider_request` and `after_provider_response` events without changing the payload. Match the last user input and the prepared system suffix by digest. Check status, tool count, assembled text deltas and final usage. Compare each turn with llama.cpp's evaluation timings and `llamacpp:tokens_predicted_total` deltas outside Memory flushes.
3. Observe the Server at the ASGI boundary without changing requests or responses. Compare Source submissions and prepared queries by label. Check `GET /v1/scopes/{scope_id}/sources` after every turn. Pause again, create a session, switch back, then reopen the original file in a new Pi process.
4. In another clean Pi home with global capture disabled, pause and resume, then repeat B as the only prompt. Check for the label in both the new prepared context and the answer. Recheck Sources after Pi exits. Stop the Server, check local capture commands offline and independently read every `pc_sources` row in journal order using read-only SQLite. Stop the model server and discard the temporary state.
