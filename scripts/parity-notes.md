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
