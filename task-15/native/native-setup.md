# Linux native test setup

The tested app was PowerContext Desktop 0.1.0 on x86-64 Linux (CachyOS). Its normal Tauri 2.11.0 executable loaded the embedded Vite production bundle at `tauri://localhost`. WebKitWebDriver 2.54.6 reported Wry 0.55.1. The app process loaded GTK 3.24.52 and WebKitGTK 2.54.6. Both the WebKit web and network processes ran. The input path used WebDriver keys and clicks, and the app used its own Rust IPC handlers. The tests did not replace IPC or use a browser preview.

## Reproduce the app setup

1. Use the revision in [the test results](results.json) in a disposable checkout. Use Rust 1.95.0, Node 24.14.1 and the dependencies pinned in the Desktop lockfiles. The test reused local dependency caches. No dependency versions or product files were edited.
2. From the checkout root, with the dependencies present, build the production UI and a native binary with embedded assets. These commands reproduce the build profile. The test kept its Cargo target directory separate for isolation.

   ```sh
   cd desktop
   node node_modules/vite/bin/vite.js build
   CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0 cargo build --offline --locked \
     --manifest-path src-tauri/Cargo.toml --bin powercontext-desktop \
     --features custom-protocol -j 1
   ```

3. Give the run a clean home and XDG directories, a private D-Bus session and an isolated X11 display. This test used a loopback-only network namespace, Xvfb 26.1 at 1440 × 960, xcompmgr, GTK's X11 backend and software GL. The native window measured 1280 × 800, including the menu. Screenshots capture the actual window on that display.
4. Set `TAURI_WEBVIEW_AUTOMATION=true` for the driver process. Start WebKitWebDriver on the isolated loopback interface. Create a W3C WebDriver session with `webkitgtk:browserOptions.binary` pointing to the built `powercontext-desktop` executable. Check the session browser name, the title **PowerContext Desktop**, the embedded origin and the rendered main region before interacting.
5. Run a disposable PowerContext Server from the same sources, backed by SQLite and limited to unauthenticated loopback. The test used HTTP contract 1.6, synthetic records and no external models. Connect through **Services & Agents** using the explicit unauthenticated loopback option. Use a local HTTP relay for the controlled response timing and statuses described in [the scenario](README.md). Seed and check fixtures through an independent client connected directly to the Server.

## Scope and limitations

- This exercised the actual Linux desktop process and WebKitGTK WebView. It used a Cargo dev build with embedded production assets, an isolated display and direct WebKitWebDriver. Debian packaging, GNOME login, install, upgrade, uninstall, signing and other operating systems are outside these results.
- A separate run followed `desktop/tests/installed_linux_workflow.py::exercise_memory` with a pre-existing synthetic service profile. The unchanged helper timed out after saving because it waits for `已保存到当前空间`. The UI displays `已保存 1 条记忆到当前空间`. A disposable helper copy changed only that expected string. It passed exact space selection, one test save, an independent Server read, search, exact readback and clipboard paste-back. The screenshot uses the fixture's own “Desktop installed CI” label. No system package was installed.
- Service errors, held replies, status substitutions and connection drops are explicitly controlled test conditions. Local HTTP cancellation can discard a response before the UI receives it. The evidence records the end-user outcome and distinguishes controlled faults from real Server reads.
- All screenshots use synthetic data. `results.json` records the commit, binary and bundle digests. The CSV includes only relevant requests and omits fixture identifiers, private paths and raw payloads.
