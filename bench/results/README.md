# Benchmark results

nauvi v0.5.0 in Rust against this port in Blood 0.0.25, on one Apple M2 Pro with macOS 27.3.1. Written by `bench/report.py`; [../README.md](../README.md) says how to run it again.

Each number is a median. Both programs run in turns, in random order, and do the same work on the same input. In brackets: the 95% interval of the ratio. "Better" is "even" when the interval comes within 3% of 1. The last column is Rust against itself: it shows how far chance alone moves a ratio. "MB" is 1,048,576 bytes where it is memory and 1,000,000 where it is the size of a file.

## 1. Core library

The library alone, in one process, without network. The outputs are byte for byte the same.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| parse pods-100.json | 3.68 ms | 0.71 ms | 0.19 (0.19 to 0.20) | Blood | 0.99 |
| table pods-100.json | 6.61 ms | 1.37 ms | 0.21 (0.20 to 0.21) | Blood | 0.99 |
| wide pods-100.json | 8.23 ms | 1.42 ms | 0.17 (0.17 to 0.17) | Blood | 1.00 |
| yaml pods-100.json | 14.3 ms | 10.0 ms | 0.70 (0.69 to 0.71) | Blood | 1.01 |
| json pods-100.json | 6.73 ms | 6.26 ms | 0.93 (0.93 to 0.94) | Blood | 0.99 |
| problems pods-100.json | 5.95 ms | 0.85 ms | 0.14 (0.14 to 0.14) | Blood | 1.00 |
| parse pods-1000.json | 40.2 ms | 7.53 ms | 0.19 (0.18 to 0.19) | Blood | 1.01 |
| table pods-1000.json | 72.2 ms | 14.0 ms | 0.19 (0.19 to 0.20) | Blood | 1.01 |
| wide pods-1000.json | 89.2 ms | 14.5 ms | 0.16 (0.16 to 0.17) | Blood | 1.00 |
| yaml pods-1000.json | 160 ms | 106 ms | 0.66 (0.65 to 0.67) | Blood | 1.00 |
| json pods-1000.json | 81.2 ms | 67.8 ms | 0.83 (0.82 to 0.85) | Blood | 0.99 |
| problems pods-1000.json | 64.8 ms | 8.82 ms | 0.14 (0.13 to 0.14) | Blood | 0.98 |
| parse pods-10000.json | 453 ms | 103 ms | 0.23 (0.22 to 0.24) | Blood | 0.99 |
| table pods-10000.json | 806 ms | 178 ms | 0.22 (0.21 to 0.23) | Blood | 0.98 |
| wide pods-10000.json | 953 ms | 179 ms | 0.19 (0.18 to 0.19) | Blood | 0.99 |
| yaml pods-10000.json | 1,729 ms | 1,134 ms | 0.66 (0.65 to 0.67) | Blood | 1.07 |
| json pods-10000.json | 951 ms | 803 ms | 0.85 (0.80 to 0.87) | Blood | 0.98 |
| problems pods-10000.json | 672 ms | 119 ms | 0.18 (0.17 to 0.18) | Blood | 1.01 |
| redact manifest-200.yaml | 5.00 ms | 4.31 ms | 0.86 (0.84 to 0.87) | Blood | 1.01 |
| kubeconfig kubeconfig-300.yaml | 3.74 ms | 1.02 ms | 0.27 (0.27 to 0.27) | Blood | 1.00 |

Peak memory of the process:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| parse pods-100.json | 12.5 MB | 6.95 MB | 0.56 (0.56 to 0.56) | Blood | 0.99 |
| table pods-100.json | 13.4 MB | 7.83 MB | 0.58 (0.58 to 0.59) | Blood | 1.00 |
| wide pods-100.json | 13.4 MB | 7.62 MB | 0.57 (0.57 to 0.57) | Blood | 1.00 |
| yaml pods-100.json | 22.3 MB | 13.1 MB | 0.59 (0.58 to 0.69) | Blood | 1.01 |
| json pods-100.json | 16.7 MB | 13.4 MB | 0.80 (0.62 to 0.81) | Blood | 0.99 |
| problems pods-100.json | 13.0 MB | 7.31 MB | 0.56 (0.56 to 0.57) | Blood | 1.00 |
| parse pods-1000.json | 81.2 MB | 47.7 MB | 0.59 (0.59 to 0.59) | Blood | 1.00 |
| table pods-1000.json | 83.6 MB | 50.3 MB | 0.60 (0.60 to 0.60) | Blood | 1.00 |
| wide pods-1000.json | 83.2 MB | 49.7 MB | 0.60 (0.59 to 0.60) | Blood | 1.00 |
| yaml pods-1000.json | 191 MB | 125 MB | 0.66 (0.65 to 0.66) | Blood | 1.00 |
| json pods-1000.json | 146 MB | 132 MB | 0.91 (0.90 to 0.92) | Blood | 1.02 |
| problems pods-1000.json | 81.9 MB | 48.4 MB | 0.59 (0.59 to 0.59) | Blood | 1.00 |
| parse pods-10000.json | 770 MB | 457 MB | 0.59 (0.59 to 0.59) | Blood | 1.00 |
| table pods-10000.json | 788 MB | 473 MB | 0.60 (0.60 to 0.60) | Blood | 1.00 |
| wide pods-10000.json | 781 MB | 471 MB | 0.60 (0.60 to 0.60) | Blood | 1.00 |
| yaml pods-10000.json | 1,682 MB | 990 MB | 0.59 (0.59 to 0.60) | Blood | 0.98 |
| json pods-10000.json | 1,142 MB | 1,090 MB | 0.95 (0.74 to 0.98) | even | 0.98 |
| problems pods-10000.json | 771 MB | 458 MB | 0.59 (0.59 to 0.59) | Blood | 1.00 |
| redact manifest-200.yaml | 5.41 MB | 3.61 MB | 0.67 (0.66 to 0.67) | Blood | 1.00 |
| kubeconfig kubeconfig-300.yaml | 6.80 MB | 6.09 MB | 0.90 (0.89 to 0.90) | Blood | 1.00 |

## 2. Command line

Whole runs, from start to exit. The binary is 19.7 MB in Rust and 5.1 MB in Blood. "kind" is a real cluster on this machine, the rest a server with recorded answers.

Time:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 4.36 ms | 1.89 ms | 0.43 (0.41 to 0.44) | Blood | 1.05 |
| `--help` | 4.58 ms | 1.90 ms | 0.41 (0.40 to 0.44) | Blood | 0.99 |
| `completions zsh` | 4.99 ms | 1.91 ms | 0.38 (0.36 to 0.39) | Blood | 1.03 |
| `get pods, 100` | 17.0 ms | 6.71 ms | 0.39 (0.38 to 0.41) | Blood | 1.00 |
| `get pods, 1000` | 96.1 ms | 24.6 ms | 0.26 (0.24 to 0.27) | Blood | 0.99 |
| `get pods, 10000` | 905 ms | 216 ms | 0.24 (0.24 to 0.24) | Blood | 0.99 |
| `get pods -o yaml, 1000` | 188 ms | 118 ms | 0.63 (0.62 to 0.63) | Blood | 1.00 |
| `get pods -o json, 1000` | 113 ms | 87.6 ms | 0.77 (0.75 to 0.80) | Blood | 0.99 |
| `problems, 1000` | 90.2 ms | 17.0 ms | 0.19 (0.18 to 0.19) | Blood | 1.01 |
| `kind: get pods` | 26.1 ms | 17.4 ms | 0.66 (0.63 to 0.70) | Blood | 0.98 |
| `kind: describe pod` | 24.1 ms | 17.6 ms | 0.73 (0.69 to 0.76) | Blood | 1.06 |
| `kind: yaml deployment` | 23.2 ms | 15.3 ms | 0.66 (0.63 to 0.74) | Blood | 0.97 |
| `kind: logs` | 10.9 ms | 7.90 ms | 0.72 (0.68 to 0.76) | Blood | 1.02 |
| `kind: top pods` | 14.1 ms | 11.3 ms | 0.80 (0.63 to 1.14) | even | 1.02 |
| `kind: exec` | 24.8 ms | 24.3 ms | 0.98 (0.85 to 1.10) | even | 1.06 |

CPU:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 3.52 ms | 1.44 ms | 0.41 (0.40 to 0.42) | Blood | 0.99 |
| `--help` | 3.54 ms | 1.45 ms | 0.41 (0.40 to 0.42) | Blood | 0.99 |
| `completions zsh` | 4.48 ms | 1.44 ms | 0.32 (0.32 to 0.33) | Blood | 1.02 |
| `get pods, 100` | 16.8 ms | 4.53 ms | 0.27 (0.26 to 0.28) | Blood | 0.99 |
| `get pods, 1000` | 94.9 ms | 21.4 ms | 0.23 (0.22 to 0.23) | Blood | 0.99 |
| `get pods, 10000` | 903 ms | 208 ms | 0.23 (0.23 to 0.24) | Blood | 0.98 |
| `get pods -o yaml, 1000` | 186 ms | 114 ms | 0.61 (0.61 to 0.62) | Blood | 1.00 |
| `get pods -o json, 1000` | 111 ms | 83.9 ms | 0.76 (0.74 to 0.78) | Blood | 1.00 |
| `problems, 1000` | 88.3 ms | 15.0 ms | 0.17 (0.17 to 0.17) | Blood | 1.01 |
| `kind: get pods` | 22.5 ms | 4.88 ms | 0.22 (0.21 to 0.23) | Blood | 1.00 |
| `kind: describe pod` | 21.9 ms | 4.73 ms | 0.22 (0.21 to 0.22) | Blood | 0.97 |
| `kind: yaml deployment` | 20.1 ms | 4.46 ms | 0.22 (0.20 to 0.23) | Blood | 1.01 |
| `kind: logs` | 6.27 ms | 3.32 ms | 0.53 (0.51 to 0.56) | Blood | 1.03 |
| `kind: top pods` | 8.04 ms | 4.22 ms | 0.52 (0.45 to 0.59) | Blood | 0.97 |
| `kind: exec` | 7.04 ms | 3.57 ms | 0.51 (0.47 to 0.54) | Blood | 1.00 |

Peak memory:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 6.16 MB | 2.55 MB | 0.41 (0.41 to 0.41) | Blood | 1.00 |
| `--help` | 6.39 MB | 2.69 MB | 0.42 (0.42 to 0.42) | Blood | 1.00 |
| `completions zsh` | 7.72 MB | 2.61 MB | 0.34 (0.34 to 0.34) | Blood | 1.00 |
| `get pods, 100` | 21.7 MB | 9.12 MB | 0.42 (0.42 to 0.42) | Blood | 1.00 |
| `get pods, 1000` | 105 MB | 45.6 MB | 0.44 (0.43 to 0.44) | Blood | 1.00 |
| `get pods, 10000` | 935 MB | 490 MB | 0.52 (0.52 to 0.53) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 230 MB | 103 MB | 0.45 (0.45 to 0.45) | Blood | 1.00 |
| `get pods -o json, 1000` | 177 MB | 120 MB | 0.68 (0.68 to 0.68) | Blood | 1.00 |
| `problems, 1000` | 102 MB | 36.4 MB | 0.35 (0.35 to 0.36) | Blood | 1.00 |
| `kind: get pods` | 15.1 MB | 6.28 MB | 0.41 (0.41 to 0.42) | Blood | 1.00 |
| `kind: describe pod` | 14.4 MB | 5.83 MB | 0.40 (0.40 to 0.41) | Blood | 1.00 |
| `kind: yaml deployment` | 13.4 MB | 5.67 MB | 0.42 (0.42 to 0.43) | Blood | 1.00 |
| `kind: logs` | 10.1 MB | 4.64 MB | 0.46 (0.46 to 0.46) | Blood | 1.00 |
| `kind: top pods` | 10.6 MB | 4.59 MB | 0.43 (0.43 to 0.44) | Blood | 1.00 |
| `kind: exec` | 10.4 MB | 4.66 MB | 0.45 (0.45 to 0.45) | Blood | 1.00 |

### 100 port-forwards at once

One `nauvi port-forward` with 100 connections open, each of which has sent a text through an echo in a pod of the kind cluster and read it back. "One each" is a server that takes one connection per upgrade (or multiplexing turned off), "shared" puts them all on one.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| 2,000 bytes, one each: time | 183 ms | 203 ms | 1.11 (0.80 to 1.85) | even | 1.02 |
| 2,000 bytes, one each: CPU | 151 ms | 174 ms | 1.15 (0.89 to 1.38) | even | 1.18 |
| 2,000 bytes, one each: memory with all open | 28.4 MB | 6.83 MB | 0.24 (0.23 to 0.25) | Blood | 1.03 |
| 2,000 bytes, one each: peak memory | 36.6 MB | 10.1 MB | 0.28 (0.27 to 0.28) | Blood | 1.03 |
| 2,000 bytes, shared: time | 112 ms | 43.3 ms | 0.39 (0.16 to 0.69) | Blood | 0.57 |
| 2,000 bytes, shared: CPU | 151 ms | 24.6 ms | 0.16 (0.12 to 0.35) | Blood | 0.61 |
| 2,000 bytes, shared: memory with all open | 16.4 MB | 4.06 MB | 0.25 (0.24 to 0.29) | Blood | 0.89 |
| 2,000 bytes, shared: peak memory | 24.5 MB | 7.41 MB | 0.30 (0.30 to 0.34) | Blood | 0.93 |
| 200,000 bytes, one each: time | 351 ms | 324 ms | 0.92 (0.74 to 1.07) | even | 0.90 |
| 200,000 bytes, one each: CPU | 239 ms | 238 ms | 1.00 (0.85 to 1.11) | even | 0.93 |
| 200,000 bytes, one each: memory with all open | 74.5 MB | 13.5 MB | 0.18 (0.18 to 0.19) | Blood | 0.98 |
| 200,000 bytes, one each: peak memory | 82.6 MB | 16.8 MB | 0.20 (0.20 to 0.21) | Blood | 0.99 |
| 200,000 bytes, shared: time | 163 ms | 113 ms | 0.69 (0.45 to 0.95) | Blood | 1.71 |
| 200,000 bytes, shared: CPU | 203 ms | 63.2 ms | 0.31 (0.29 to 0.35) | Blood | 1.09 |
| 200,000 bytes, shared: memory with all open | 55.1 MB | 6.28 MB | 0.11 (0.11 to 0.13) | Blood | 1.02 |
| 200,000 bytes, shared: peak memory | 63.3 MB | 9.62 MB | 0.15 (0.15 to 0.16) | Blood | 1.02 |

## 3. Backend of the app

Without its window. The original writes each batch of rows as JSON for its web view, and that is in its time; the port has no second process to write for.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| 1000 pods: connect and discover | 6.43 ms | 4.89 ms | 0.76 (0.60 to 1.07) | even | 0.68 |
| 1000 pods: then the first rows | 99.8 ms | 23.4 ms | 0.23 (0.19 to 0.29) | Blood | 0.97 |
| 1000 pods: 20,000 changes | 1,404 ms | 457 ms | 0.33 (0.32 to 0.33) | Blood | 1.00 |
| 1000 pods: CPU of all of it | 1,451 ms | 379 ms | 0.26 (0.26 to 0.27) | Blood | 0.99 |
| 1000 pods: memory after it | 12.5 MB | 10.5 MB | 0.84 (0.82 to 0.87) | Blood | 0.98 |
| 10000 pods: connect and discover | 5.95 ms | 6.61 ms | 1.11 (0.96 to 1.72) | even | 0.84 |
| 10000 pods: then the first rows | 771 ms | 184 ms | 0.24 (0.23 to 0.24) | Blood | 1.01 |
| 10000 pods: 20,000 changes | 1,418 ms | 487 ms | 0.34 (0.34 to 0.36) | Blood | 0.96 |
| 10000 pods: CPU of all of it | 2,144 ms | 550 ms | 0.26 (0.25 to 0.26) | Blood | 1.01 |
| 10000 pods: memory after it | 42.2 MB | 28.8 MB | 0.68 (0.60 to 0.97) | Blood | 0.98 |
| one connected cluster at rest | 5.12 MB | 2.30 MB | 0.45 (0.44 to 0.46) | Blood | 1.00 |
| each further cluster | 0.97 MB | 0.26 MB | 0.27 (0.25 to 0.28) | Blood | 0.98 |

## 4. The whole app with its window

The bundle is 76 MB in Rust and 18 MB in Blood. Memory and CPU count WebKit's processes for the app that started them. The CPU at rest is taken over 3 seconds; the port draws its window again only every 15 seconds while nothing on it moves (about 15 ms of CPU), which those 3 seconds may miss.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| 1000 pods: start until the window is on the screen | 330 ms | 253 ms | 0.77 (0.70 to 0.85) | Blood | 1.04 |
| 1000 pods: start until all is still | 1,210 ms | 964 ms | 0.80 (0.76 to 0.83) | Blood | 1.03 |
| 1000 pods: CPU until then | 1,285 ms | 732 ms | 0.57 (0.54 to 0.59) | Blood | 1.00 |
| 1000 pods: memory then | 162 MB | 111 MB | 0.68 (0.65 to 0.72) | Blood | 1.03 |
| 1000 pods: CPU per second at rest | 6.38 ms | 2.15 ms | 0.34 (0.23 to 3.94) | even | 1.01 |
| 1000 pods: 20,000 changes | 2,160 ms | 1,095 ms | 0.51 (0.49 to 0.65) | Blood | 0.88 |
| 1000 pods: CPU for them | 1,730 ms | 688 ms | 0.40 (0.39 to 0.41) | Blood | 0.97 |
| 1000 pods: memory after them | 170 MB | 112 MB | 0.66 (0.62 to 0.67) | Blood | 1.03 |
| 10000 pods: start until the window is on the screen | 329 ms | 251 ms | 0.76 (0.67 to 0.88) | Blood | 0.97 |
| 10000 pods: start until all is still | 2,047 ms | 1,135 ms | 0.55 (0.48 to 0.60) | Blood | 1.06 |
| 10000 pods: CPU until then | 2,079 ms | 903 ms | 0.43 (0.42 to 0.46) | Blood | 1.01 |
| 10000 pods: memory then | 199 MB | 139 MB | 0.70 (0.63 to 0.76) | Blood | 0.96 |
| 10000 pods: CPU per second at rest | 6.25 ms | 2.22 ms | 0.35 (0.17 to 5.07) | even | 1.04 |
| 10000 pods: 20,000 changes | 2,147 ms | 1,111 ms | 0.52 (0.49 to 0.70) | Blood | 1.03 |
| 10000 pods: CPU for them | 1,789 ms | 761 ms | 0.43 (0.41 to 0.45) | Blood | 0.99 |
| 10000 pods: memory after them | 200 MB | 144 MB | 0.72 (0.69 to 0.76) | Blood | 0.98 |
