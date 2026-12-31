# nauvi in Blood

A port of [nauvi](https://github.com/nexburst/nauvi) v0.5.0 to [Blood](https://blood-lang.org) 0.0.26, for macOS, Linux and Windows: the Kubernetes command line,
the MCP server for AI assistants and the desktop app, written again from the Rust and Svelte original, with a benchmark of the two.

> **Not for production clusters.** Blood is pre-alpha, and its TLS and cryptography are not audited. This is an experiment to compare
> two languages on the same program. Use the original for real work.

![nauvi problems by both programs, side by side: the same answer, Rust 23.7 ms, Blood 17.4 ms](docs/race.png)

The same question to the same cluster, asked by both, with a clock: `scripts/race.py` does it on your machine
([how](#build-and-run)). This is the middle one of five races; from race to race it is 1.1 to 1.4 times. All the numbers, also the ones where Blood loses: [below](#which-one-is-faster).

![Pods in the original, left, and in this port, right](docs/compare/04-pods-dark.jpg)

The original is on the left, the port on the right, each with its own data: the original draws the test cluster of its repository. All 18 views in both themes: [docs/compare](docs/compare/README.md). A tour of the app in two minutes, in Spanish, with sound: [docs/tour.mp4](docs/tour.mp4), filmed by `scripts/tour/run.sh`.

## Install

macOS (Apple silicon) and Linux:

```sh
curl -fsSL https://raw.githubusercontent.com/nexburst/nauvi-blood/main/install.sh | sh
```

Windows (x86-64), in PowerShell:

```powershell
irm https://raw.githubusercontent.com/nexburst/nauvi-blood/main/install.ps1 | iex
```

From a copy of the repository, `./install.sh --build` or `install.ps1 -Build` builds it on your computer instead. Everything about it, also how to take it away: [docs/install.md](docs/install.md).

## Build and run

On Linux `scripts/setup-linux.sh` installs what a build needs; on Windows `scripts\setup-windows.ps1` does; a Mac needs the Command Line Tools for Xcode 26 and
[Blood 0.0.26](AGENTS.md#what-it-needs). Then, on macOS and Linux (on Windows use `scripts\blood.ps1` and `.exe` outputs):

```sh
scripts/blood build cli --release -o target/nauvi           # the command line
scripts/app.sh                                              # macOS: target/nauvi.app, with the command line in it as target/nauvi
scripts/blood build win --release -o target/nauvi-desktop   # Linux: the app
target/nauvi --kubeconfig PATH get pods -A
target/nauvi-desktop --kubeconfig PATH
```

[AGENTS.md](AGENTS.md) has the tests, the packages, and what is different on each system.

`nauvi --help` lists every command; they are the original's, with the same arguments. Without `--kubeconfig` both read `KUBECONFIG` and then
`~/.kube/config`, as the original does. The app has a settings folder of its own (`com.nauvi.blood`, where the system keeps them),
so an installed nauvi keeps its settings; `--config-dir DIR` takes another. `nauvi mcp` changes no cluster that either app marks read-only.
This port has versions of its own: 0.5.1 is still a port of nauvi 0.5.0. `nauvi --build` tells the two programs apart: only this one knows it,
and it says the commit it was built from.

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
| Core library | the original's unit tests, ported with it, and the bytes checked before each benchmark | `scripts/blood test`: 1,092 pass |
| Desktop app | every one of the original's 145 backend commands has its place here ([PARITY.md](PARITY.md)); its views next to the original's | [docs/compare](docs/compare/README.md) |

[PARITY.md](PARITY.md) says where every module went and **lists what still differs**. The most visible: the app is a native window instead of a
web view, and it does not install updates by itself.

[BUGS.md](BUGS.md) lists the 37 bugs of the original that turned up on the way. They are fixed here. 12 were seen in the original as it runs, the
other 25 were read in its source. Two of the 12 show Kubernetes Secrets in clear (1 and 27), so they are worth a look if you use the
original. `scripts/bugs.py target/kind.kubeconfig` shows six in both programs, in half a minute.

## Which one is faster?

This port, in nearly everything measured, on one Apple M2 Pro. In no row is the original ahead; a few are even. Medians. "MB" is 1,048,576 bytes of memory, or 1,000,000 bytes of a file.

| | Rust | Blood | |
|---|--:|--:|---|
| Core: read 1,000 pods from JSON | 40.2 ms | 7.53 ms | 5.3× faster |
| Core: the table of 1,000 pods | 72.2 ms | 14.0 ms | 5.2× faster |
| `nauvi get pods`, 1,000 pods | 96.1 ms | 24.6 ms | 3.9× faster |
| `nauvi get pods -o json`, 1,000 pods | 113 ms | 87.6 ms | 1.3× faster |
| `nauvi get pods` on a real cluster of 18 pods | 26.1 ms | 17.4 ms | 1.5× faster |
| Size of the command line | 19.7 MB | 5.1 MB | 3.9× smaller |
| Backend: 20,000 changes among 1,000 pods | 1,404 ms | 457 ms | 3.1× faster |
| Backend: memory after them | 12.5 MB | 10.5 MB | a sixth less |
| App: start until its window shows | 330 ms | 253 ms | 1.3× faster |
| App: start until nothing moves, 1,000 pods | 1,210 ms | 964 ms | 1.3× faster |
| App: 20,000 changes, until still again | 2,160 ms | 1,095 ms | 2.0× faster |
| App: memory with 1,000 pods | 162 MB | 111 MB | a third less |
| 100 port-forwards, 200 KB each, a connection for each: memory | 74.5 MB | 13.5 MB | 5.5× less |
| Size of the app | 76 MB | 18 MB | 4.2× smaller |

Where it is even (the interval of the ratio holds 1):

| | Rust | Blood |
|---|--:|--:|
| 100 port-forwards of 2,000 bytes, a connection for each: time | 183 ms | 203 ms |
| 100 port-forwards of 200 KB, a connection for each: time | 351 ms | 324 ms |
| Backend: connect and discover, 10,000 pods | 5.95 ms | 6.61 ms |
| `nauvi exec` on a real cluster | 24.8 ms | 24.3 ms |
| App: CPU per second at rest, 1,000 pods | 6.4 ms | 2.2 ms |

The last one is even only because it is measured over 3 seconds and this app draws itself again every 15 or so: most samples are far below the
original's, the one that catches a drawing is above. Rust against itself is within 7% of 1 in most rows; the port-forwards, the connecting
and one row of the app are noisier, and the results say by how much.

These were measured with Blood 0.0.25, on macOS. All numbers, with how they were taken: [bench/results](bench/results/README.md). To run them again: [bench](bench/README.md).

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
[notices](vendor/BLOOD-THIRD-PARTY-NOTICES.md). The fonts are IBM Plex Mono and, on Linux, Inter, both under the SIL Open Font License
([one](fonts/OFL.txt), [the other](fonts/linux/OFL-Inter.txt)).
