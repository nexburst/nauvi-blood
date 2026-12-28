# nauvi in Blood

A port of [nauvi](https://github.com/nexburst/nauvi) v0.5.0 to [Blood](https://blood-lang.org) 0.0.25: the Kubernetes command line,
the MCP server for AI assistants and the desktop app, written again from the Rust and Svelte original, with a benchmark of the two.

> **Not for production clusters.** Blood is pre-alpha, and its TLS and cryptography are not audited. This is an experiment to compare
> two languages on the same program. Use the original for real work.

![Pods in the original, left, and in this port, right](docs/compare/04-pods-dark.jpg)

The original is on the left, the port on the right. All 18 views in both themes: [docs/compare](docs/compare/README.md).

## Build and run

You need macOS on Apple silicon, the Xcode command line tools with a macOS 15 or 26 SDK, and [Blood 0.0.25](https://blood-lang.org).

```sh
scripts/app.sh                                              # target/nauvi.app, with the command line in it as target/nauvi
target/nauvi --kubeconfig PATH get pods -A                  # the command line
target/nauvi-desktop --kubeconfig PATH                      # the app
```

`nauvi --help` lists every command; they are the original's, with the same arguments. Without `--kubeconfig` both read `KUBECONFIG` and then
`~/.kube/config`, as the original does. The app keeps its settings in the original's folder: give it `--config-dir DIR` to try it beside
an installed nauvi.

The API server must speak TLS 1.3, which every Kubernetes since 1.19 does. Blood has no TLS 1.2.

## Is it the same program?

| Part | How it was compared | Result |
|---|---|---|
| Command line | `scripts/parity.sh`: the official binary and this one, same arguments, same cluster; stdout, stderr and exit code | 664 cases, one difference, on purpose (bug 2 in [BUGS.md](BUGS.md)) |
| MCP server | `scripts/mcp.sh`: raw protocol lines, every tool, 30 calls at once, write tools under each mode | 724 comparisons, no difference |
| Core library | the original's unit tests, ported with it, and the bytes checked before each benchmark | `scripts/blood test`: TESTS pass |
| Desktop app | every one of the original's 145 backend commands has its place here ([PARITY.md](PARITY.md)); its views next to the original's | [docs/compare](docs/compare/README.md) |

[PARITY.md](PARITY.md) says where every module went and **lists what still differs**. The most visible: the app is a native window instead of a
web view, it does not install updates by itself, clicked `nauvi://` links do not reach it, and only macOS was built and run.

[BUGS.md](BUGS.md) lists the 28 bugs of the original that turned up on the way. They are fixed here. Two of them show Kubernetes Secrets in
clear (1 and 27), so they are worth a look if you use the original.

## Which one is faster?

HEADLINE

All numbers, losses included, with how they were taken: [bench/results](bench/results/README.md). To run them again: [bench](bench/README.md).

Two things to know before you quote a number. The port reads JSON into one flat buffer while the original builds a tree of objects, and a good
part of the lead comes from that choice, not from the language. And the original's backend also writes every row as JSON for its web view,
work that a native window does not have.

## Work on it

```sh
scripts/blood test                 # everything; scripts/blood test PACKAGE for one
scripts/blood check PACKAGE
scripts/parity.sh 'get pods'       # against the original, on the kind cluster in .100x/kind.kubeconfig
target/nauvi-desktop --kubeconfig KIND --config-dir SCRATCH --play play/sheet.txt    # drives the app without a window and takes pictures
```

[PORTING.md](PORTING.md) has the packages, the shared pieces and what is surprising in Blood; [DESKTOP.md](DESKTOP.md) the same for the app.

## Licences

MIT, as the original: [LICENSE](LICENSE), copyright the nauvi contributors. `vendor/` holds parts of Blood's own packages (`tls` with client
certificates added, `vt`, and `pty`, whose few lines of C open a terminal) under [its MIT licence](vendor/BLOOD-LICENSE) and
[notices](vendor/BLOOD-THIRD-PARTY-NOTICES.md). The font is IBM Plex Mono, under the [SIL Open Font License](fonts/OFL.txt).
