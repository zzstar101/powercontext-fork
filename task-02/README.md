# Pi capture and recall at [196501ddc](https://github.com/zzstar101/powercontext-fork/commit/196501ddc847f495fcd3d2afb0eb806a60949e9a)

Pi 0.82.1 and Node 22.19.0 ran the extension over RPC with an authenticated PowerContext Server and a fresh SQLite database. Both Pi and the Server used the local Qwen3.5-4B-Q4_K_M model on llama.cpp b13852. All prompts were synthetic.

| Turn | Capture | Pi tokens in / out | llama.cpp output delta | Recall | Source POST |
| --- | --- | ---: | ---: | --- | --- |
| A | Enabled | 1,237 / 2 | 2 | Empty | 202, position 1 |
| B | Paused | 1,444 / 10 | 10 | Ready, 638 bytes | None |
| C | Resumed | 1,479 / 2 | 2 | Ready, 638 bytes | 202, position 2 |

Each turn produced an HTTP 200 stream and nonempty text. Pi stopped normally and made no tool calls. The local server counted 9 evaluations and 435 generated tokens. These include 14 tokens for the three Pi turns, 10 for a fresh recall check, 409 for memory processing and 2 for the startup probe.

- Pi history and context preparation included all three turns. Exactly two Source submissions arrived. The public API after Pi exited and a read-only query after Server shutdown both returned A once and C once, with turn IDs 1 and 3. B did not appear after resume.
- The prepared context on B matched the system message suffix sent to the provider, by length and digest. B returned A’s random label. Repeating B as the first prompt in a fresh Pi home with global capture disabled returned the same label, with zero Source writes or flushes.
- Repeating pause and resume, invalid arguments, paused search and offline status behaved as documented. The plugin started enabled in a new session, restored the pause when switching back and cleared it on process restart.

Memory processing for A and C exceeded Pi’s one-second flush budget. The Server finished in 178.9 s and 194.0 s respectively. The retries after B and on session switch processed zero Sources.

This run used serialized RPC. The [reproduction steps](reproduction.md) give the local settings and checks. Multiple-extension tests, Gateway checks and interactive UI behavior are outside this live-model run.
