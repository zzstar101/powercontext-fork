# Fixed batch tracking across failed navigation

[Task 03 in PR #3647](https://github.com/oceanbase/powercontext/pull/3647/commits/09c3bef77bb643e09a1af9dc835232f0494e164f)

A signed-in Chromium tab used a local PowerContext Server with access enforcement and a disposable SQLite database. The Source API accepted 70 synthetic conversations. The test set the cursor directly in this database to model worker progress. Playwright controlled the navigation failures.

| Browser action | Cursor | Target | Latest input | Result |
| --- | ---: | ---: | ---: | --- |
| Select **Track up to here** after 60 inputs | 40 | 60 | 60 | Pending |
| Add 10 more inputs and interrupt a Scope change | 50 | 60 | 70 | [Original Scope and cutoff retained](scope-disconnect.png) |
| Return HTTP 204 for the Topic Memory link | 60 | 60 | 70 | [Batch complete with newer input](completion-after-204.png) |
| Open Topic Memory successfully and go back | 60 | — | 70 | Tracking cleared |

A separate run exercised a disconnect, HTTP 503 and HTTP 204 on both Scope changes and page changes. All six cases kept the original target. When a status read also failed, the panel marked its last known positions. A denial discarded them, including when a plain 401 left the original workspace in place and its next status read could not connect.

## Reproduce the browser regressions

With Chromium installed, run the following from the checkout root.

```sh
uv run --locked --group website-tests pytest -q tests/e2e/test_dashboard_batch_progress.py
```

These regressions drive Chromium through the Dashboard test client with SQLite. The screenshots above used Uvicorn on loopback and the Dashboard sign-in form. No background worker or external model was required.
