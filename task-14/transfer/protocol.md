# Supplemental transfer check

The proposed source is frozen at `41e2ae3f0bdc368bfe8fd415035b00d63d8b97cc`. The base checkout is `1b70268206147b499aab3f049bb80b1af8d77cea`. Both use their own PowerContext installations. A separate session wrote the eight synthetic windows after the proposed commit was published. The author of the cases could see the task contract and the known failure category. This is an additional diagnostic and is separate from the published evaluation dataset and from the reviewer’s own windows.

Before generation, record SHA-256 for the cases, this protocol and the script. Leave those files unchanged across all arms. Use the same public model settings, context window, template and llama.cpp build as the existing Task 14 evidence. Use a new temporary SQLite database with full-text retrieval for each window and reopen it to read the result.

For each model and mode, process all eight inputs in the same order on each checkout. Do not retry individual outcomes to select preferred responses. Preserve the configured provider correction allowance for malformed replies. Report cases with generation errors or one-pass fallback separately. No failed call can count as a clean exclusion or positive retention.

- Count required retention when a single saved fact cites exactly the policy Source and contains all predeclared required terms in its text. This measures technical anchors. Manually inspect each saved fact against its meaning separately.
- Count an unwanted observation once per window if any saved text or description contains one of its predeclared excluded markers, ignoring case, or cites a non-policy Source. Extra candidates do not on their own invalidate the independent retention count.
- A strict pass needs exactly one artifact, correct anchors and citation, no unwanted observation and a successful direct run in the requested mode.
- Omissions and leaks can overlap. A clean-looking zero-artifact window misses the required policy. Token and citation checks alone cannot judge paraphrases, so item-level observations and raw replies stay local and any material semantic caveats are recorded separately.

The experiment exercises a real durable write/read path. It does not measure arbitrary deployment models, multi-window revisions, cross-provider generalization or production frequency.
