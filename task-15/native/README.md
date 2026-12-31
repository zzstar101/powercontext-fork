# Native Desktop evidence for #3688

[Measured results](results.json) · [Selected HTTP observations](requests.csv) · [Screenshots](screenshots/)

## How to reproduce

Use commit `1fbcf878b76ae7b6bd807e41fd69c63b72370ad4`. Follow [the build and display steps](native-setup.md). Each language run used a separate temporary SQLite database and a fresh app profile.

1. Create a space with two notes containing `release`. Update the first note twice through the normal artifact API with the revision precondition. Its third revision should say Friday. Use a second client for all fixture writes. Connect Desktop through a loopback HTTP relay and let every identity check complete normally.
2. Search for `release` in **Memories**. Delay the first successful `POST /v1/memory/search` response for 16.2 seconds. The native client timed out after about 15 seconds and kept the input. Tab to **Retry** and press Enter twice while the next response is pending. The search showed progress, then two matches. Both requests used the same verified space, query and limit of 10.
3. Open the Friday note. Delay the first successful exact detail response for 16.2 seconds. Both result rows, the selected row and the query stayed visible. From the independent client, update the same note to Monday with `If-Match: "revision:3"`. Verify that searching afresh returns revision 4 and that exact reads of revisions 3 and 4 return Friday and Monday respectively.
4. Tab to the detail **Retry** button and press Space twice during the pending read. Open **Revision details** after it finishes. Both Desktop GETs targeted the same space, artifact and revision 3. Desktop displayed Friday and revision 3. The main runs issued no Desktop writes. Repeat in Chinese dark mode using **重试**.

| Run | Observed search timeout | Observed detail timeout | Desktop searches | Desktop detail revisions |
| --- | ---: | ---: | ---: | --- |
| English light | 15.22 s | 15.15 s | 2 | 3, 3 |
| Chinese dark | 15.06 s | 15.20 s | 2 | 3, 3 |

These times run from the first HTTP request observed at the relay until the timeout appeared in the UI. UI polling introduces a small measurement delay.

## Additional checks

- A second transient failure restored keyboard focus. A double click while each retry was pending produced one additional request. An empty response replaced the error.
- Delayed responses did not repopulate old results after switching query, entry, space or service. Repointing the loopback relay at a second real Server with a different deployment ID cleared the old context and requested confirmation. Interrupting a post-read identity check retained the existing **Retry read** recovery.
- A controlled 404 reported that revision 3 was unavailable. A controlled 403 cleared results and details. Access recovery performed a new search. These were client-response checks with simulated statuses, without any account change or revision deletion.
- In a separate save case, Desktop sent one explicit save. A controlled 500 interrupted its automatic revision-1 read. Retry issued a second GET for the same revision. Independent readback found one saved note and the relay observed no repeated save, edit or forget request.

## Evidence guide

| Native window | English light | Chinese dark |
| --- | --- | --- |
| Search timeout | [01](screenshots/01-search-timeout-en.png) | [01](screenshots/01-search-timeout-zh.png) |
| Search progress | [02](screenshots/02-search-progress-en.png) | [02](screenshots/02-search-progress-zh.png) |
| Detail timeout and retained selection | [03](screenshots/03-detail-timeout-en.png) | [03](screenshots/03-detail-timeout-zh.png) |
| Detail progress | [04](screenshots/04-detail-progress-en.png) | [04](screenshots/04-detail-progress-zh.png) |
| Exact version and content | [05](screenshots/05-exact-revision-en.png) | [05](screenshots/05-exact-revision-zh.png) |

Additional windows show [revision unavailable](screenshots/06-unavailable-revision.png), [access recovery](screenshots/07-access-recovery.png), [the new space](screenshots/08-new-space.png), [the read after a confirmed save](screenshots/09-automatic-read-after-save.png) and [clipboard paste-back](screenshots/workflow-ui.png).
