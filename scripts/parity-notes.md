## Known differences

What still differs from the original on purpose or because Blood 0.0.25 cannot do it. Bugs of the original that are fixed here are in `BUGS.md`.

- TLS 1.3 only: Blood has no TLS 1.2. A server or proxy that only speaks 1.2 is refused with an error that says so.
- YAML syntax errors in a kubeconfig have other words, at the same place.
- U+2028 and a tab inside `[..]` are accepted in a kubeconfig.
- Watch batches go out 150 ms after their first change.
- `delete` of many objects and the requests for Helm releases go one after the other.
- `Conn.open` tries the addresses of a name in order; it has no quick fall back from IPv6 to IPv4.
- An interactive session sees a new window size within 250 ms, and ending it drops output that had not arrived.
- 100 port-forwards to a server without multiplexing take 191 MB; the original takes at most 41 MB.
- MCP: a number too big for a float in an unknown field gets an answer; a first message that is not `initialize` is shown as it came on stderr.
- Removing a context from a kubeconfig keeps the owner of the file; a flattened kubeconfig lists its fields in another order.

The desktop app, everywhere:

- It is a native window drawn by Blood, not a web view. Text is set by the system, so letter spacing, button widths and a few line breaks differ by a point or two.
- The position of the window is not remembered (its size is), and the app quits when its last window closes.
- A clicked `nauvi://` link does not reach it: Blood's windows do not get the system's "open this address" event. `nauvi-desktop nauvi://...` and `nauvi show` work.
- It uses the same settings file and the same socket for a second launch as the original: do not run both at once.
- "Update" opens the release page; it does not install by itself.
- News from the cluster shows up to 1 second late, and a job that another window started is told after 2 seconds.
- Scrollbars lie over the content; selects are drawn, not the system's; number fields have no arrows; text areas have no resize handle; the Menu key does nothing (Shift+F10 does).
- Nothing blurs behind a dialog, buttons do not shrink when pressed, and four small animations are missing (calm water drawing in, the knot of the wake line, a cluster mooring in the hotbar, the ring of a recovered cluster).
- "Reduce motion" is read from macOS only.

The desktop app, by part:

- YAML editor: no dragging of selected text, no selection in the comparison of two versions, Ctrl+arrow moves by word, Chinese and Japanese are always two columns wide, and a search has no look-behind, `\p{..}` or named groups.
- Details: text cannot be selected in the panel (it can be copied with the buttons and menus); long values scroll sideways.
- Logs: a flood of lines waits at its source, so nothing is skipped and there is no "skipped" line; only the text colours of ANSI codes are shown.
- Port-forwards: an address of this machine with letters outside ASCII is refused.
- Tables: the stripe of a row stays at the left when it scrolls sideways; the dialogs for paths are the app's own; a file cannot be dropped into Create.
- Clusters: under about 860 points the catalog narrows its columns instead of scrolling.
- Settings: a change of a Helm repository shows on the Charts page after the next visit or Refresh. Diagnostics have no line about the web view.
- Windows and Linux: only macOS on Apple silicon was built and run.
