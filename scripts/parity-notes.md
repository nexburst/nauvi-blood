## Known differences

What still differs from the original on purpose or because Blood 0.0.26 cannot do it. Bugs of the original that are fixed here are in `BUGS.md`.

- TLS 1.3 only: Blood has no TLS 1.2. A server or proxy that only speaks 1.2 is refused with an error that says so.
- YAML syntax errors in a kubeconfig have other words, at the same place.
- U+2028 and a tab inside `[..]` are accepted in a kubeconfig.
- Watch batches go out 150 ms after their first change.
- `delete` of many objects and the requests for Helm releases go one after the other.
- `Conn.open` tries the addresses of a name in order; it has no quick fall back from IPv6 to IPv4.
- An interactive session sees a new window size within 250 ms, and ending it drops output that had not arrived.
- An answer that is not a list, an object or JSON is refused in the original's words, but only what every object has is checked: `metadata`, its texts, labels, annotations and the year of its times. A `spec` or `status` of the wrong shape reads as empty where the original refuses the whole list of pods, nodes or namespaces.
- An error answer without a `code` keeps its HTTP status, and one that is a list is shown as it came: ` (429)` and `[]` where the original says ` (0)` (bug 33 in `BUGS.md`).
- A field given twice in an object: the original takes the last one, the port the first. An answer with `Transfer-Encoding: identity`: the original waits for ever, the port reads it. A damaged gzip answer has other words, a creation time after the year 2262 has no age instead of `0s`, and the column in an error about a broken text can differ.
- `nauvi watch` says "watch stream failed: " before the reason when its connection breaks.
- The words of TLS and name errors are the original's, to the byte: they name the manual of rustls, which is not used here, and on Linux they are macOS's words for a name that is not found.
- A server that cannot be reached and that the system gives up on before the 30 seconds are over: the error does not end with "(timed out after 30 s)".
- A client key that is not a key fails with Blood's words, not with "failed to parse private key as RSA, ECDSA, or EdDSA".
- `nauvi --build` says that this is the port; the original does not know it.
- The only code that is not Blood is `vendor/pty/pty.c`, 1,006 lines of C of Blood's own package `pty`: `fork` and `exec` for the terminals of the app.
- MCP: a last line without a newline is answered; the original drops it.
- MCP: a number too big for a float in an unknown field gets an answer; a first message that is not `initialize` is shown as it came on stderr.
- Removing a context from a kubeconfig keeps the owner of the file; a flattened kubeconfig lists its fields in another order.

The desktop app, everywhere:

- It is a native window drawn by Blood, not a web view. Text is set by the system, so letter spacing, button widths and a few line breaks differ by a point or two.
- A clicked `nauvi://` link opens in it when macOS gives it the links. With the original installed too, macOS chose the original here: then `open -a target/nauvi.app nauvi://...` does it.
- A link that comes while the app has no window opens in the main one; the original opens another window for its cluster.
- It has a settings folder, a socket, a log and a cache of its own (`com.nauvi.blood`), so it does not see what was set in the original. `nauvi mcp` reads both settings files, the original's only to obey a read-only or protected mode set there.
- It says that it is the port: the title of its windows ends with "nauvi (Blood)", the welcome page and About warn that it is experimental and not for production clusters, About and the diagnostics say "the port to Blood", and Report a bug opens an issue in this repository.
- The update note tells of releases of the original, and opens their page; it does not install anything.
- News from the cluster shows up to 1 second late, and a job that another window started is told after 2 seconds.
- Scrollbars lie over the content; selects are drawn, not the system's; number fields have no arrows; text areas have no resize handle; the Menu key does nothing (Shift+F10 does).
- Nothing blurs behind a dialog, buttons do not shrink when pressed, and the calm water of an empty list is there at once instead of drawing in the first time.
- "Reduce motion" is read from macOS only.

The desktop app, by part:

- YAML editor: no dragging of selected text, no selection in the comparison of two versions, letters that join (Arabic) are drawn apart because each has a cell of its own, Ctrl+arrow moves by word, Chinese and Japanese are always two columns wide, and a search has no look-behind, `\p{..}` or named groups.
- Details: a name too long for two lines is cut in the middle, whole in its tip. Text cannot be selected in the panel (it can be copied with the buttons and menus); long values scroll sideways.
- Logs: a flood of lines waits at its source, so nothing is skipped and there is no "skipped" line; only the text colours of ANSI codes are shown.
- Port-forwards: an address of this machine with letters outside ASCII is refused.
- Tables: the stripe of a row stays at the left when it scrolls sideways; the dialogs for paths are the app's own; a file cannot be dropped into Create.
- Small windows: the window does not get smaller than 760 x 480, and under 1,000 points an open panel covers the table until it is closed (bug 29 in `BUGS.md`). In a window under 640 points high the dock opens at most 40% high. A zoom that would leave the layout less than 760 x 480 waits until the window grows. The header gives up words, never a button: "Also connected", the name of the app, part of the cluster's name, the words of the problem pill, those of the connection.
- Clusters: under about 860 points the catalog narrows its columns instead of scrolling.
- Settings: a change of a Helm repository shows on the Charts page after the next visit or Refresh. Diagnostics have no line about the web view.
- Linux: the package is an archive that `install.sh` unpacks for one user; there is no .deb, .rpm or AppImage, and no apt repository. A Mac with an Intel processor has no build.
- Windows: all tests and the played scripts pass there, in a real window too. Five of the tests end at once: what they check only a Unix has. Not tried: a scaled screen (125% and more), several screens, and the comparison scripts with the original.
