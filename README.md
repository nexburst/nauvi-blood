# nauvi in Blood

A port of [nauvi](https://github.com/nexburst/nauvi) v0.5.0 to [Blood](https://blood-lang.org) 0.0.25: the Kubernetes command line,
the MCP server for AI assistants and the desktop app, written again from the Rust and Svelte original, with a benchmark of the two.

> **Not for production clusters.** Blood is pre-alpha, and its TLS and cryptography are not audited. This is an experiment to compare
> two languages on the same program. Use the original for real work.

![nauvi problems by both programs, side by side: the same answer, Rust 23.7 ms, Blood 17.4 ms](docs/race.png)

The same question to the same cluster, asked by both, with a clock: `scripts/race.py` does it on your machine
([how](#build-and-run)). This is the middle one of five races; from race to race it is 1.1 to 1.4 times. All the numbers, also the ones where Blood loses: [below](#which-one-is-faster).

![Pods in the original, left, and in this port, right](docs/compare/04-pods-dark.jpg)

The original is on the left, the port on the right, each with its own data: the original draws the test cluster of its repository. All 18 views in both themes: [docs/compare](docs/compare/README.md). A tour of the app in two minutes, in Spanish, with sound: [docs/tour.mp4](docs/tour.mp4), filmed by `scripts/tour/run.sh`.

## Build and run

You need macOS on Apple silicon, the Xcode command line tools with a macOS 15 or 26 SDK, and [Blood 0.0.25](https://blood-lang.org).

```sh
scripts/app.sh                                              # target/nauvi.app, with the command line in it as target/nauvi
target/nauvi --kubeconfig PATH get pods -A                  # the command line
target/nauvi-desktop --kubeconfig PATH                      # the app
```

`nauvi --help` lists every command; they are the original's, with the same arguments. Without `--kubeconfig` both read `KUBECONFIG` and then
`~/.kube/config`, as the original does. The app has a settings folder of its own (`~/Library/Application Support/com.nauvi.blood`),
so an installed nauvi keeps its settings; `--config-dir DIR` takes another. `nauvi mcp` changes no cluster that either app marks read-only.
Both programs call themselves `nauvi 0.5.0`; `nauvi --build` tells them apart, only this one knows it, with the commit it was built from.

To see it next to the original, on a cluster of its own (needs docker and kubectl, takes a minute):

```sh
scripts/setup.sh                                            # the official v0.5.0 binary, checked, and a kind cluster with demo objects
scripts/race.py target/kind.kubeconfig problems              # one command, both programs, side by side with the clock
```

That prints the picture above with your numbers, and the bars run while it measures. Any command that only reads works too, for example `get pods -A`.

`~/.kube/config` is not used by any of the scripts here.

The API server must speak TLS 1.3, which every Kubernetes since 1.19 does. Blood has no TLS 1.2.

## Is it the same program?

| Part | How it was compared | Result |
|---|---|---|
| Command line | `scripts/parity.sh`: the official binary and this one, same arguments, same cluster; stdout, stderr and exit code | 746 cases, the same but for four, on purpose (bugs 2 and 27 in [BUGS.md](BUGS.md)) |
| MCP server | `scripts/mcp.sh`: raw protocol lines, every tool, 30 calls at once, write tools under each mode | 609 comparisons and a burst of 30 calls, no difference |
| Core library | the original's unit tests, ported with it, and the bytes checked before each benchmark | `scripts/blood test`: 1,085 pass |
| Desktop app | every one of the original's 145 backend commands has its place here ([PARITY.md](PARITY.md)); its views next to the original's | [docs/compare](docs/compare/README.md) |

[PARITY.md](PARITY.md) says where every module went and **lists what still differs**. The most visible: the app is a native window instead of a
web view, it does not install updates by itself, and only macOS has the app. The command line also builds for Linux on ARM
(`scripts/linux.sh`), where a dozen commands gave the same output as on the Mac.

[BUGS.md](BUGS.md) lists the 37 bugs of the original that turned up on the way. They are fixed here. 12 were seen in the original as it runs, the
other 25 were read in its source. Two of the 12 show Kubernetes Secrets in clear (1 and 27), so they are worth a look if you use the
original. `scripts/bugs.py target/kind.kubeconfig` shows six in both programs, in half a minute.

## Which one is faster?

This port, in nearly everything measured, on one Apple M2 Pro. Medians; Rust against itself stays within 5% of 1 on recorded answers, and
moves up to 7% on the real cluster.

| | Rust | Blood | |
|---|--:|--:|---|
| Core: read 1,000 pods from JSON | 40.4 ms | 7.31 ms | 5.5× faster |
| Core: the table of 1,000 pods | 71.5 ms | 13.9 ms | 5.1× faster |
| `nauvi get pods`, 1,000 pods | 95.6 ms | 24.2 ms | 4.0× faster |
| `nauvi get pods -o json`, 1,000 pods | 109 ms | 86.8 ms | 1.3× faster |
| `nauvi get pods` on a real cluster of 18 pods | 25.5 ms | 17.8 ms | 1.4× faster |
| Size of the command line | 19.7 MB | 5.1 MB | 3.9× smaller |
| Backend: 20,000 changes among 1,000 pods | 1,311 ms | 457 ms | 2.9× faster |
| App: start until its window shows | 308 ms | 240 ms | 1.3× faster |
| App: 20,000 changes, until still again | 2,136 ms | 1,109 ms | 1.9× faster |
| App: memory with 1,000 pods | 156 MB | 129 MB | a sixth less |
| Size of the app | 76 MB | 18 MB | 4.2× smaller |

Where it loses:

| | Rust | Blood | |
|---|--:|--:|---|
| App: start until nothing moves, 1,000 pods | 1,181 ms | 1,267 ms | 1.1× slower |
| App: CPU per second at rest, 10,000 pods | 8.1 ms | 11.4 ms | 1.4× more |
| Backend: memory after 20,000 changes, 1,000 pods | 11.9 MB | 26.3 MB | 2.2× more |
| Core: memory to read a kubeconfig of 300 contexts | 6.8 MB | 8.2 MB | 1.2× more |
| 100 port-forwards to a server without multiplexing | 41 MB | 191 MB | 4.7× more |

All numbers, losses included, with how they were taken: [bench/results](bench/results/README.md). To run them again: [bench](bench/README.md).

Two things to know before you quote a number. The port reads JSON into one flat buffer while the original builds a tree of objects, and a good
part of the lead comes from that choice, not from the language. And the original's backend also writes every row as JSON for its web view,
work that a native window does not have.

## Work on it

```sh
scripts/blood test                 # everything; scripts/blood test PACKAGE for one
scripts/blood check PACKAGE
scripts/parity.sh 'get pods'       # against the original, on the cluster of scripts/setup.sh; without an argument, all 746 cases
scripts/mcp.sh                     # the MCP server against the original
scripts/shots.sh target/kind.kubeconfig OUT                  # pictures of the app at four sizes
target/nauvi-desktop --kubeconfig KIND --config-dir SCRATCH --play play/sheet.txt    # drives the app without a window and takes pictures; --shown: with one
```

[PORTING.md](PORTING.md) has the packages, the shared pieces and what is surprising in Blood; [DESKTOP.md](DESKTOP.md) the same for the app.

## Licences

MIT, as the original: [LICENSE](LICENSE), copyright the nauvi contributors. `vendor/` holds parts of Blood's own packages (`tls` with client
certificates added, `vt`, and `pty`, with the only code here that is not Blood: 1,006 lines of C
from that package, which start and end the programs of a terminal) under [its MIT licence](vendor/BLOOD-LICENSE) and
[notices](vendor/BLOOD-THIRD-PARTY-NOTICES.md). The font is IBM Plex Mono, under the [SIL Open Font License](fonts/OFL.txt).
