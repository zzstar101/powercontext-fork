# Live Pi verification at [310180a82](https://github.com/zzstar101/powercontext-fork/commit/310180a82c7cd9837104946d11d1baafee1052b3)

**Passed.** Pi 0.82.1 (Node 22.19.0) ran the PR extension via RPC against an authenticated PowerContext Server and fresh SQLite database. Both Pi and Server generation used local Qwen3.5-4B-Q4_K_M on llama.cpp b13852. No model fixtures were used.

| Turn | Capture | Pi tokens in / out | llama.cpp output delta | Recall | Source POST |
|---|---|---:|---:|---|---|
| A | Enabled | 1,228 / 2 | 2 | Empty | 202, position 1 |
| B | Paused | 1,434 / 10 | 10 | Ready, 638 bytes | None |
| C | Resumed | 1,469 / 2 | 2 | Ready, 638 bytes | 202, position 2 |

Each turn produced one HTTP 200 stream, nonempty text, a normal stop and zero tool calls. Pi usage matched llama.cpp evaluation logs and `/metrics` deltas. Nine local evaluations generated 445 tokens in total, split across the three turns (14), a fresh recall check (10), four Memory calls (419) and startup readiness (2).

- **Capture.** Pi history and `/v1/context/prepare` showed A, B, C. Exactly two `POST /v1/sources/content` requests arrived. The Scope listing after Pi exited and a read-only check of all `pc_sources` rows after Server shutdown showed A and C once each, from turns 1 and 3. No B, commands or backfill appeared.
- **Recall.** B's prepared context matched Pi's outgoing system-message suffix by byte count and SHA-256. B returned A's random label exactly. Repeating B alone in a fresh Pi home with global capture disabled returned the same label, with zero Source writes or flushes.
- **Controls.** Repeated pause/resume, invalid arguments, paused search and offline status passed. New sessions started enabled. Switching back restored the pause. Restarting Pi cleared it.

**Timing.** Memory processing for A and C exceeded Pi's one-second flush budget. The Server finished in 272 s and 269 s respectively. Scope-only retries after B and at session switch each processed zero Sources.

The check used serialized synthetic RPC requests. The Gateway and interactive UI were outside its scope. See [reproduction steps](reproduction.md) for the model setup and controls.
