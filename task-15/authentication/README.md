# Retrying a search or exact revision during an authentication outage

[Task 15 in PR #3688](https://github.com/oceanbase/powercontext/pull/3688/commits/307dc4a8ee0fa76dd82ecd2edec531b53942cce5)

The Linux Tauri app made three attempts for each read. A delayed response triggered its 15-second timeout. The next attempt received HTTP 503 with `authentication_unavailable` from the Server. **Retry** retained keyboard focus and the third attempt succeeded.

| Native window | Search after 503 | Detail after 503 | Selected revision after recovery | Measurements |
| --- | --- | --- | --- | --- |
| English, light | [Same query](02-auth-search-en.png) | [Retry revision 3](04-auth-detail-en.png) | [Friday, revision 3](05-exact-revision-en.png) | [English](observations-en.json) |
| Chinese, dark | [Same query](02-auth-search-zh.png) | [Retry revision 3](04-auth-detail-zh.png) | [Friday, revision 3](05-exact-revision-zh.png) | [Chinese](observations-zh.json) |

Every search used `release` in the same Scope. Every detail request used the same artifact ID and revision 3, even after an independent client published revision 4. The identity responses immediately before and after each read were successful and matched. Each run recorded 26 matching identity responses in total. Desktop sent no memory writes.

## Reproduce the native scenario

1. Use the linked commit and the [Linux build and display procedure](../native/native-setup.md) through step 4. The app used the production UI embedded in a Cargo dev build, WebKitGTK and WebKitWebDriver on an isolated Xvfb display.
2. Run the Server from this checkout with a disposable SQLite database, enforced access and a temporary bearer identity map. Use a synthetic principal with explicit viewer and contributor access to the test Scope. Connect Desktop through a loopback relay using session-only credential storage. Keep fixture setup on a separate direct HTTP client.
3. Publish a release plan through revision 3 and a second matching note. Type `release`. Delay forwarding the first successful search response for 16.2 seconds. Activate **Retry** twice by keyboard while the read starts. Check that only one new request reaches the relay.
4. For the second search request only, make the disposable identity file unavailable while the Server handles that request. Restore it before forwarding the response. Check the Server's 503 code and the successful identity reads on both sides. Activate **Retry** again and check that both results appear.
5. Open the revision 3 row. Repeat the delayed response and outage for this exact revision. After the timeout, publish revision 4 with the independent client and verify both versions remain readable. Confirm that the recovered view shows revision 3.

The relay controlled the response timing and the availability of the fixture file. The Server generated the 503 responses through its identity provider. The WebView used the application's Rust IPC and HTTP client throughout. A separate relay-simulated 403 cleared the protected results and detail pane. These checks cover the Linux application and synthetic records. They do not establish OS installation, upgrade or other platform behavior.

## Reproduce the UI regressions

```sh
cd desktop
pnpm exec vitest run ui/tests/memory.test.tsx --maxWorkers=1
```

The UI tests use simulated IPC and cover the same second failure as well as the access recovery cases.
