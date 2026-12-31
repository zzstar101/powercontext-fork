# Source and run provenance

The workflow was executed directly from the checked-in file at `5cad197783699a3e41117910c9a493d95dad2779`. The Python module was mounted read-only, its filesystem identity matched the working file and the function imported by `installed_linux_ui.py` was the same function exercised. No alternative workflow module was present in the isolated run.

| Item | Verified value |
| --- | --- |
| Workflow commit | `5cad197783699a3e41117910c9a493d95dad2779` |
| Native build and picker scenario commit | `cc9374cca9e571034dc917e168c767e0a44cec80` |
| Only changed file | `desktop/tests/installed_linux_workflow.py`, one line replaced |
| Parent workflow Git blob | `a60669babdbf2944dd504ed28e1baed4e2cacebd` |
| Committed workflow Git blob | `c310365020d850755232fe7303529701b1169656` |
| Parent workflow SHA-256 | `e639032e30b77dfcec8069990a8454e0c2d20dc7928c4932ee929717dc07db4a` |
| Committed and executed workflow SHA-256 | `758a88a6e91847fb14401e6d82c13e278f854c4951b7d93f9651a9c86802b068` |
| Native executable SHA-256 | `23bafcf9c66ac3232be92a0e6405323aabefa77767456823ab79e8286fd504fb` |
| Embedded JavaScript SHA-256 | `10480b0f08b8b51b521cb0f29ef37006e15d2fc06e99b7ac008ed55c31f7fc15` |

The parent workflow waited for `已保存到当前空间`, which omits the count. A temporary trial used `已保存 1 条记忆到当前空间`. The trial file and final committed workflow are byte-for-byte identical. The final run loaded the repository file itself. The trial file was outside the test environment. The diff preserves exact space selection, write, independent search and readback, UI search and detail, clipboard paste-back and stability checks.

## Verify in a checkout containing both commits

```sh
head=5cad197783699a3e41117910c9a493d95dad2779
parent=cc9374cca9e571034dc917e168c767e0a44cec80
workflow=desktop/tests/installed_linux_workflow.py
test "$(git rev-parse "$head^")" = "$parent"
git diff --numstat "$parent" "$head"
git diff "$parent" "$head" -- "$workflow"
git diff --exit-code "$parent" "$head" -- desktop/ui desktop/src-tauri src
for ref in "$parent" "$head"
do
  git rev-parse "$ref:$workflow"
  git show "$ref:$workflow" | sha256sum
  git rev-parse "$ref:desktop/ui" "$ref:desktop/src-tauri" "$ref:src"
done
```

The expected tree IDs agree across both revisions.

| Directory | Git tree |
| --- | --- |
| `desktop/ui` | `577ffc8bf0408788e467b8343bc0f94766c4475c` |
| `desktop/src-tauri` | `b587c4432a60d905dca713c6eb5b76f5ad1c957d` |
| `src` | `58d01097ae4cb662440f0917942e562faf8f28a3` |

The executable digest identifies the tested local build. Rebuilding on another machine may produce a different binary. Use `sha256sum -c SHA256SUMS` from the extracted evidence directory to verify the files in this archive.
