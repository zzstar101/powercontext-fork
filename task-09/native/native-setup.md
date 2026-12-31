# Linux native test setup

The tested app was PowerContext Desktop 0.1.0 on x86-64 Linux (CachyOS). Its normal Tauri 2.11.0 executable loaded the embedded Vite production bundle at `tauri://localhost`. WebKitWebDriver 2.54.6 reported Wry 0.55.1. The app process loaded GTK 3.24.52 and WebKitGTK 2.54.6. Both the WebKit web and network processes ran. The input path used WebDriver keys and clicks, and the app used its own Rust IPC handlers. The tests did not replace IPC or use a browser preview.

## Reproduce the app setup

1. For the exact run provenance, build the application from `cc9374cca` and load the workflow from `5cad19778`. The two revisions have the same application and Server sources. See [source verification](provenance.md). Use Rust 1.95.0, Node 24.14.1 and the dependencies pinned in the Desktop lockfiles. The test reused local dependency caches. No dependency versions or product files were edited.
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
- The checked-in workflow ran against an isolated synthetic profile prepared with the repository’s own seed helper. A local relay logged the selected ID and save count without modifying HTTP statuses. The screenshot label “Desktop installed CI” comes from this fixture. The [separate picker checks](README.md) used additional controlled response conditions.
- The earlier keyboard and paging tests used controlled service errors, held replies, status substitutions and connection drops. HTTP cancellation can discard a response before the UI receives it. The evidence records the end-user outcome.
- All screenshots use synthetic data. The results file records the source, executable and bundle digests. The CSVs contain selected observations with identifiers and raw payloads omitted.
