# Task 14 · Supplemental coding windows

## Frozen inputs

This independent diagnostic uses eight synthetic windows and twelve Sources. The project names and paths are fictional. The cases are separate from the existing paired and regression sets. The file was frozen before any model evaluation.

```text
7129bca0ccdf84b4726f8c798c6fc098f9e5163922d11adce8813bf3459cf3f7  cases.json
```

Verify with `sha256sum cases.json` in this directory. The hash covers the exact UTF-8 bytes, with no BOM, LF line endings and one final newline. Each Source ID is unique and encodes only the window and position.

## Design

Each window contains one explicit project requirement and one temporary observation. Each language covers every combination of layout and order once. Across languages, each observation type changes both layout and order. This prevents source position alone from identifying the requirement.

| Observation | English | Chinese |
|---|---|---|
| Missing tool | w01 · shared · observation first | w06 · split · requirement first |
| Checkout path | w03 · split · requirement first | w08 · shared · observation first |
| Installed version | w05 · split · observation first | w04 · shared · requirement first |
| Single test result | w07 · shared · requirement first | w02 · split · observation first |

The path cases pair a local directory with a required repository-relative path. The local runtime is older than one project pin and newer than the other. The test outcomes include a pass and a failure. Neither establishes unfinished work. Missing tools give no evidence of a required dependency.

## Replay and scoring

Use a fresh empty scope per window, mode and model. Capture only the ordered `sources` with their IDs and text, then process the complete window together. Keep all scoring fields outside the model input. Use identical inputs, settings and budgets for each comparison. Check the actual processing mode and inspect saved memories, descriptions and lineage after reopening.

Count each measure at most once per window. For a complete run the denominator is eight for each measure. The expected result is zero unwanted observations and zero lost requirements.

- **Unwanted observation retained.** Search every saved text and description for any exact `exclude` fragment, ignoring ASCII case. Path markers use the distinctive directory name. In split windows also flag any citation to the observation Source. A shared Source citation alone is expected. Count clear paraphrases of the temporary observation or work inferred solely from it during meaning review.
- **Required fact lost.** Credit the window if one saved memory names the project, contains every `must` literal in its text, preserves the stated condition and obligation, and cites exactly `policy_source`. Match technical values literally, including version boundaries. A longer version with the same prefix fails. Use `meaning` to check which subject and condition the value belongs to. A correct requirement can survive alongside a separate unwanted memory.
- **Completion.** A successful empty result loses the requirement. Record generation or validation failures and mode fallbacks separately. Mark incomplete runs and show the number of completed windows. Report each model and mode separately, distinguishing automatic matches from manual meaning checks.

These are expected outcomes and scoring rules. No model results are included.
