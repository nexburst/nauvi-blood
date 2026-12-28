# Bugs of nauvi v0.5.0 (Rust) that are fixed here

Found while porting. Each one: where it is in the original, how it shows, and what the Blood version does. "Proved" says how we know:
*run* (seen with the official binary), *read* (from the source only).

| # | Where | What goes wrong | Here | Proved | Test |
|---|---|---|---|---|---|
| 1 | `src/helm/manifest.rs:75-100` (`redact_manifest`) | **A Secret of a Helm release is shown in clear** when its document does not parse as serde_yaml wants it: a field given twice, a byte order mark at the start, an integer over 64 bits. The document is then printed as it is, with its `data`. Also through `nauvi mcp` | Such a document is hidden as a whole | run | `helm/manifest_tests.blood`: a repeated field..., a secret that cannot be read... |
| 2 | `src/exec.rs:223,233` (`read_to_string`, error ignored) | The output of `nauvi exec` without a terminal **is lost whole** if one byte of it is not UTF-8 (a binary file, Latin-1 text), and the command still succeeds | The bytes that are not text become `�`, the rest is shown | run | `shell/exec_tests.blood` |
| 3 | `src/terminal.rs:182-201` | **A lost connection looks like a normal exit**: `nauvi exec -it`, `attach` and `debug` end without a word and with exit code 0 | It fails with "the connection to the session was lost: ..." | read | - |
| 4 | `desktop/src/settings.rs:872-880` (`flush`) | Settings that cannot be written (disk full, no permission) are only a line in the log: **the user loses them without knowing** | The window says so | read | - |
| 5 | `src/main.rs`, `completions` | `nauvi completions bash \| head -1` **sometimes panics** with a Rust message, when the reader closes early | It ends quietly | run | - |
| 6 | `desktop/ui-src/src/lib/stores/watch.svelte.ts`, `components/WakeLine.svelte` | After a switch of the cluster **the footer's wake line keeps the hours of the cluster before**, until the Overview of the new one opens | The log of a cluster is read at the switch | read | `win/tests.blood` |
| 7 | `components/WakeLine.svelte` (`hourLabel`), `components/WatchLog.svelte` (`hourTitle`) | The hours are local even when the settings say times are in UTC, while every other time on screen follows the setting | They follow it | read | - |
| 8 | `desktop/src/commands/kubeconfig_edit.rs:20-32` (`cmd_plan_context_removal`) | "Remove from kubeconfig…" of a cluster connected in the background **never works**: the dialog is made to say "It is disconnected in this window first", but the backend already refuses the plan. The UI tests do not see it, their fake backend plans | It is planned; the window disconnects before it removes. The removal itself is still refused while a window is connected | read | `desk/edit_tests.blood` |
| 9 | `desktop/src/redact.rs` (`FIELD`) | **A secret stays in the app's log** when the word before its name names one too: of `the secret token=abc` the pattern takes `secret` with the value `token=abc`, sees prose and goes on after it | Prose is left after its name only, so `token=abc` is read and masked | read | `desk/log_tests.blood` |
| 10 | `src/resources/columns.rs` (`restarts`), `ui-src/src/lib/columns.ts:360` | **Sorting pods by Restarts puts 12 before 3**: the column is text, so its numbers are compared letter by letter | They are compared as numbers | run | `sheet/columns_tests.blood` |
