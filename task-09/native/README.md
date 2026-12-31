# Native Desktop evidence for #3691

[Build and workflow SHAs](provenance.md) · [Results](results.json) · [Screenshots](screenshots/)

**The committed Linux memory workflow passed at `5cad19778`** in a native Tauri window with real SQLite data. This commit changes one expected notification. The executable, embedded UI and Server code are unchanged from the tested parent `cc9374cca`. See [native setup](native-setup.md) for build details and qualification limits.

## Reproduce the current workflow

1. Start with an isolated XDG data directory and call the repository's `seed_profile` from `desktop/tests/linux_installed_acceptance.py`. The installed workflow starts with a saved service profile. Check it with `read_seeded_profile` and confirm its visibility with `wait_packaged_page`. This makes **连接已有服务** available. A fresh service list instead shows **连接服务**.
2. Create 52 accessible spaces on a temporary SQLite Server. List the first 50 and the remaining two with the returned cursor. Give two nondefault spaces on different pages the same title **Desktop installed CI**. Record their distinct IDs and confirm their page positions. Seed a separate existing note in the second-page target. Confirm that the search marker `desktopinstalledci` has no matches in the target, its namesake or the default space.
3. In the real WebKit session, call the checked-in `installed_linux_workflow.py::exercise_memory` with the second-page ID. It connects to the loopback Server, opens **Memories**, searches titles for `installed`, selects that ID and checks the active mark before saving the note. Require the full confirmation **已保存 1 条记忆到当前空间**.
4. Verify the marker and exact revision independently through the Server. The UI also searches, opens the record, copies its content and pastes it back into search. Confirm that the pasted value remains stable, the original note is still readable, and the seeded profile remains present after the application exits.

The [write observations](workflow-requests.csv) show one save, addressed to the selected ID. Independent marker counts changed from 0 to 1 in that space and remained 0 in both controls. This check used no simulated HTTP statuses. The four checks in the repository workflow all passed. The separate Linux harness test file passed 39 cases.

## Keyboard and paging checks on the unchanged app

These tests used the parent build at `cc9374cca` with two independent SQLite Servers. The [listing trace](requests.csv) records the measured results and controlled HTTP faults.

1. Create 58 spaces on the first Server. Determine their actual order with `GET /v1/scopes?limit=50` and the returned cursor. Rename rows 49 and 55 to **Release Assistant**, row 50 to **Roadmap Tracker** and row 51 to **Next Launch**. Recheck the order. Put a Wednesday note in row 49 and a Friday note in row 55. Save a different note in a third space. In this run 52 titles also contained `Atlas`.
2. Start in that third space under **Memories**. Tab to the top-bar picker, press Enter and type `ase Ass`. Check that only the two matching IDs are counted. Press Down twice and Enter. The native app opened the Friday note and returned focus to the picker. Reopen it, search again and highlight the other result. The check mark stayed with Friday. Escape left it active.
3. In the unfiltered list, the selected space appears above the first 50 rows until its page arrives. Tab to **Load more spaces** and press Enter. With no further input the highlight landed on **Next Launch**. All 58 IDs were unique. Repeat with the second response held at the HTTP relay. Press Up twice, confirm row 49 is highlighted, then release the response and press Enter. The Wednesday note opened. Clearing a search and highlighting the pinned row before page one arrived also preserved that ID.
4. Search `Atlas`, load both pages and compare the 52 IDs. Change the query to a nonmatch. A fresh request had no cursor and the list was empty. Hold another `Atlas` response, replace the query with `ase Ass` and release the held response. Only the new matches remained. One controlled 500 followed by keyboard **Retry** repeated the same title query.
5. Hold the title response, press Escape, then drop the subsequent connection identity check. Desktop hid the old row. **Retry read** restored the verified original space. A list error with a healthy identity check preserved the current content.
6. In the Chinese run, use 51 spaces on one service and two on another. With the current ID as the only row on page two, loading more highlighted it and Enter kept the selection. Release the old service's held result after searching the new service. Only its own result remained.
7. Separately simulate an invalid cursor (HTTP 400 with `invalid_cursor`), an HTTP 403 on listing, and a discovery report without `list_scopes` while retaining `get_scope`. Restarting the list sent no cursor. Exact ID lookup worked in both restricted cases. The last case issued zero list requests after reactivation.

## Evidence guide

| Native window images | Observable result |
| --- | --- |
| [01](screenshots/01-same-name-keyboard.png), [02](screenshots/02-target-content.png), [03](screenshots/03-current-and-highlight.png) | Same title, distinct IDs, target note, active check mark and independent highlight |
| [04](screenshots/04-first-appended.png), [07](screenshots/07-last-page-zh.png) | First appended row and the current-only last page |
| [05](screenshots/05-retry.png), [06](screenshots/06-interrupted-after-escape.png), [08](screenshots/08-expired-cursor-zh.png) | Search retry, connection recovery and cursor restart |
| [09](screenshots/09-new-service-zh.png), [10](screenshots/10-exact-only-zh.png) | Current service after a late reply and access by exact ID |
| [Saved record](screenshots/workflow-detail.png), [counted confirmation and pasted content](screenshots/workflow-ui.png) | Current checked-in workflow on the second-page target |

The list restrictions and network faults were fixture conditions. No real account permissions changed. Released HTTP responses could be cancelled by the native layer. These observations establish the visible outcome without claiming that every obsolete response reached React.
