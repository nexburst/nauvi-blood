# Benchmark results

nauvi v0.5.0 in Rust against this port in Blood 0.0.25, on one Apple M2 Pro with macOS 27.3.1. Written by `bench/report.py`; [../README.md](../README.md) says how to run it again.

Each number is a median. Both programs run in turns, in random order, and do the same work on the same input. In brackets: the 95% interval of the ratio. "Better" is "even" when the interval comes within 3% of 1. The last column is Rust against itself: it shows how far chance alone moves a ratio.

## 1. Core library

The library alone, in one process, without network. The outputs are byte for byte the same.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| parse pods-100.json | 3.69 ms | 0.71 ms | 0.19 (0.19 to 0.20) | Blood | 1.01 |
| table pods-100.json | 6.75 ms | 1.40 ms | 0.21 (0.20 to 0.21) | Blood | 1.01 |
| wide pods-100.json | 8.24 ms | 1.43 ms | 0.17 (0.17 to 0.18) | Blood | 1.00 |
| yaml pods-100.json | 14.2 ms | 9.84 ms | 0.69 (0.69 to 0.70) | Blood | 1.00 |
| json pods-100.json | 6.70 ms | 6.25 ms | 0.93 (0.92 to 0.94) | Blood | 1.00 |
| problems pods-100.json | 6.00 ms | 0.85 ms | 0.14 (0.14 to 0.14) | Blood | 1.00 |
| parse pods-1000.json | 40.4 ms | 7.31 ms | 0.18 (0.18 to 0.18) | Blood | 0.99 |
| table pods-1000.json | 71.5 ms | 13.9 ms | 0.19 (0.19 to 0.20) | Blood | 1.00 |
| wide pods-1000.json | 89.4 ms | 14.5 ms | 0.16 (0.16 to 0.17) | Blood | 1.00 |
| yaml pods-1000.json | 160 ms | 106 ms | 0.66 (0.66 to 0.67) | Blood | 1.00 |
| json pods-1000.json | 81.8 ms | 68.8 ms | 0.84 (0.83 to 0.86) | Blood | 0.99 |
| problems pods-1000.json | 63.9 ms | 8.79 ms | 0.14 (0.14 to 0.14) | Blood | 1.00 |
| parse pods-10000.json | 459 ms | 111 ms | 0.24 (0.23 to 0.26) | Blood | 1.01 |
| table pods-10000.json | 794 ms | 180 ms | 0.23 (0.22 to 0.24) | Blood | 0.99 |
| wide pods-10000.json | 963 ms | 186 ms | 0.19 (0.18 to 0.21) | Blood | 1.01 |
| yaml pods-10000.json | 1,733 ms | 1,133 ms | 0.65 (0.63 to 0.66) | Blood | 1.03 |
| json pods-10000.json | 941 ms | 808 ms | 0.86 (0.83 to 0.88) | Blood | 0.99 |
| problems pods-10000.json | 684 ms | 124 ms | 0.18 (0.17 to 0.19) | Blood | 1.03 |
| redact manifest-200.yaml | 4.92 ms | 4.25 ms | 0.86 (0.86 to 0.87) | Blood | 1.00 |
| kubeconfig kubeconfig-300.yaml | 3.75 ms | 1.35 ms | 0.36 (0.36 to 0.36) | Blood | 1.00 |

Peak memory of the process:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| parse pods-100.json | 12.5 MB | 6.88 MB | 0.55 (0.55 to 0.55) | Blood | 1.00 |
| table pods-100.json | 13.5 MB | 7.80 MB | 0.58 (0.58 to 0.58) | Blood | 1.00 |
| wide pods-100.json | 13.4 MB | 7.61 MB | 0.57 (0.57 to 0.57) | Blood | 1.00 |
| yaml pods-100.json | 22.2 MB | 13.2 MB | 0.59 (0.59 to 0.60) | Blood | 1.00 |
| json pods-100.json | 16.6 MB | 13.5 MB | 0.81 (0.77 to 0.82) | Blood | 1.02 |
| problems pods-100.json | 13.0 MB | 7.30 MB | 0.56 (0.56 to 0.56) | Blood | 1.00 |
| parse pods-1000.json | 81.2 MB | 47.7 MB | 0.59 (0.59 to 0.59) | Blood | 1.00 |
| table pods-1000.json | 83.6 MB | 50.3 MB | 0.60 (0.60 to 0.60) | Blood | 1.00 |
| wide pods-1000.json | 83.2 MB | 49.7 MB | 0.60 (0.60 to 0.60) | Blood | 1.00 |
| yaml pods-1000.json | 191 MB | 125 MB | 0.66 (0.65 to 0.66) | Blood | 1.01 |
| json pods-1000.json | 147 MB | 133 MB | 0.90 (0.89 to 0.91) | Blood | 1.01 |
| problems pods-1000.json | 81.9 MB | 48.4 MB | 0.59 (0.59 to 0.59) | Blood | 1.00 |
| parse pods-10000.json | 770 MB | 457 MB | 0.59 (0.59 to 0.59) | Blood | 1.00 |
| table pods-10000.json | 787 MB | 473 MB | 0.60 (0.60 to 0.60) | Blood | 1.00 |
| wide pods-10000.json | 781 MB | 470 MB | 0.60 (0.60 to 0.60) | Blood | 1.00 |
| yaml pods-10000.json | 1,677 MB | 989 MB | 0.59 (0.53 to 0.60) | Blood | 1.00 |
| json pods-10000.json | 1,151 MB | 1,091 MB | 0.95 (0.76 to 0.98) | even | 1.00 |
| problems pods-10000.json | 771 MB | 458 MB | 0.59 (0.59 to 0.59) | Blood | 1.00 |
| redact manifest-200.yaml | 5.39 MB | 3.58 MB | 0.66 (0.66 to 0.66) | Blood | 1.00 |
| kubeconfig kubeconfig-300.yaml | 6.83 MB | 8.17 MB | 1.20 (1.20 to 1.20) | Rust | 1.00 |

## 2. Command line

Whole runs, from start to exit. The binary is 19.7 MB in Rust and 5.1 MB in Blood. "kind" is a real cluster on this machine, the rest a server with recorded answers.

Time:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 4.30 ms | 1.89 ms | 0.44 (0.43 to 0.46) | Blood | 1.01 |
| `--help` | 4.26 ms | 1.90 ms | 0.45 (0.44 to 0.45) | Blood | 1.01 |
| `completions zsh` | 4.92 ms | 1.88 ms | 0.38 (0.38 to 0.39) | Blood | 0.99 |
| `get pods, 100` | 17.1 ms | 6.70 ms | 0.39 (0.39 to 0.40) | Blood | 1.00 |
| `get pods, 1000` | 95.6 ms | 24.2 ms | 0.25 (0.25 to 0.26) | Blood | 1.00 |
| `get pods, 10000` | 902 ms | 215 ms | 0.24 (0.24 to 0.24) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 185 ms | 116 ms | 0.62 (0.62 to 0.63) | Blood | 1.00 |
| `get pods -o json, 1000` | 109 ms | 86.8 ms | 0.80 (0.79 to 0.81) | Blood | 1.01 |
| `problems, 1000` | 91.6 ms | 17.5 ms | 0.19 (0.18 to 0.19) | Blood | 0.99 |
| `kind: get pods` | 25.5 ms | 17.8 ms | 0.70 (0.64 to 0.73) | Blood | 1.07 |
| `kind: describe pod` | 23.8 ms | 18.1 ms | 0.76 (0.70 to 0.79) | Blood | 1.02 |
| `kind: yaml deployment` | 22.5 ms | 16.3 ms | 0.72 (0.69 to 0.76) | Blood | 1.01 |
| `kind: logs` | 12.0 ms | 9.75 ms | 0.81 (0.59 to 0.92) | Blood | 0.98 |
| `kind: top pods` | 15.2 ms | 13.0 ms | 0.85 (0.76 to 0.93) | Blood | 0.99 |
| `kind: exec` | 25.2 ms | 23.4 ms | 0.93 (0.83 to 1.06) | even | 0.95 |

CPU:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 3.52 ms | 1.44 ms | 0.41 (0.40 to 0.42) | Blood | 1.00 |
| `--help` | 3.52 ms | 1.47 ms | 0.42 (0.40 to 0.42) | Blood | 1.01 |
| `completions zsh` | 4.51 ms | 1.45 ms | 0.32 (0.31 to 0.33) | Blood | 0.99 |
| `get pods, 100` | 17.0 ms | 4.52 ms | 0.27 (0.26 to 0.28) | Blood | 1.00 |
| `get pods, 1000` | 94.7 ms | 21.3 ms | 0.23 (0.22 to 0.23) | Blood | 1.00 |
| `get pods, 10000` | 896 ms | 207 ms | 0.23 (0.23 to 0.24) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 183 ms | 112 ms | 0.61 (0.61 to 0.62) | Blood | 1.00 |
| `get pods -o json, 1000` | 107 ms | 82.9 ms | 0.77 (0.77 to 0.79) | Blood | 1.00 |
| `problems, 1000` | 89.2 ms | 15.1 ms | 0.17 (0.17 to 0.17) | Blood | 1.00 |
| `kind: get pods` | 22.2 ms | 5.81 ms | 0.26 (0.25 to 0.28) | Blood | 1.02 |
| `kind: describe pod` | 21.0 ms | 5.60 ms | 0.27 (0.26 to 0.27) | Blood | 1.00 |
| `kind: yaml deployment` | 20.6 ms | 5.50 ms | 0.27 (0.26 to 0.28) | Blood | 1.01 |
| `kind: logs` | 6.85 ms | 5.10 ms | 0.74 (0.72 to 0.79) | Blood | 1.00 |
| `kind: top pods` | 6.78 ms | 4.72 ms | 0.70 (0.67 to 0.72) | Blood | 0.97 |
| `kind: exec` | 6.74 ms | 4.94 ms | 0.73 (0.72 to 0.76) | Blood | 1.03 |

Peak memory:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 6.16 MB | 2.53 MB | 0.41 (0.41 to 0.41) | Blood | 1.00 |
| `--help` | 6.41 MB | 2.72 MB | 0.42 (0.42 to 0.43) | Blood | 1.00 |
| `completions zsh` | 7.72 MB | 2.59 MB | 0.34 (0.34 to 0.34) | Blood | 1.00 |
| `get pods, 100` | 21.7 MB | 9.09 MB | 0.42 (0.42 to 0.42) | Blood | 1.00 |
| `get pods, 1000` | 105 MB | 45.6 MB | 0.44 (0.44 to 0.44) | Blood | 1.00 |
| `get pods, 10000` | 935 MB | 490 MB | 0.52 (0.52 to 0.53) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 230 MB | 103 MB | 0.45 (0.45 to 0.45) | Blood | 1.00 |
| `get pods -o json, 1000` | 177 MB | 120 MB | 0.68 (0.68 to 0.68) | Blood | 0.99 |
| `problems, 1000` | 103 MB | 36.4 MB | 0.35 (0.35 to 0.36) | Blood | 1.00 |
| `kind: get pods` | 15.1 MB | 6.33 MB | 0.42 (0.42 to 0.42) | Blood | 1.00 |
| `kind: describe pod` | 14.4 MB | 5.87 MB | 0.41 (0.40 to 0.41) | Blood | 1.00 |
| `kind: yaml deployment` | 13.4 MB | 5.75 MB | 0.43 (0.43 to 0.43) | Blood | 1.00 |
| `kind: logs` | 10.1 MB | 4.72 MB | 0.47 (0.47 to 0.47) | Blood | 1.00 |
| `kind: top pods` | 10.6 MB | 4.70 MB | 0.44 (0.44 to 0.45) | Blood | 1.00 |
| `kind: exec` | 10.4 MB | 4.70 MB | 0.45 (0.45 to 0.46) | Blood | 1.00 |

## 3. Backend of the app

Without its window. The original writes each batch of rows as JSON for its web view, and that is in its time; the port has no second process to write for.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| 1000 pods: connect and discover | 6.24 ms | 5.97 ms | 0.96 (0.83 to 1.02) | even | 0.96 |
| 1000 pods: then the first rows | 98.6 ms | 30.5 ms | 0.31 (0.29 to 0.32) | Blood | 1.00 |
| 1000 pods: 20,000 changes | 1,311 ms | 457 ms | 0.35 (0.33 to 0.36) | Blood | 0.98 |
| 1000 pods: CPU of all of it | 1,409 ms | 375 ms | 0.27 (0.26 to 0.27) | Blood | 1.00 |
| 1000 pods: memory after it | 11.9 MB | 26.3 MB | 2.21 (2.16 to 2.30) | Rust | 1.00 |
| 10000 pods: connect and discover | 5.71 ms | 5.77 ms | 1.01 (0.78 to 1.54) | even | 1.03 |
| 10000 pods: then the first rows | 774 ms | 185 ms | 0.24 (0.23 to 0.25) | Blood | 0.98 |
| 10000 pods: 20,000 changes | 1,378 ms | 485 ms | 0.35 (0.35 to 0.36) | Blood | 1.03 |
| 10000 pods: CPU of all of it | 2,144 ms | 549 ms | 0.26 (0.25 to 0.26) | Blood | 0.99 |
| 10000 pods: memory after it | 42.9 MB | 32.2 MB | 0.75 (0.74 to 0.81) | Blood | 1.03 |
| one connected cluster at rest | 5.14 MB | 2.38 MB | 0.46 (0.46 to 0.47) | Blood | 0.99 |
| each further cluster | 0.99 MB | 0.25 MB | 0.26 (0.25 to 0.27) | Blood | 1.00 |

## 4. The whole app with its window

The bundle is 76 MB in Rust and 18 MB in Blood. Memory and CPU count WebKit's processes for the app that started them.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| 1000 pods: start until the window is on the screen | 308 ms | 240 ms | 0.78 (0.74 to 0.82) | Blood | 1.00 |
| 1000 pods: start until all is still | 1,181 ms | 1,267 ms | 1.07 (1.02 to 1.09) | even | 1.00 |
| 1000 pods: CPU until then | 1,305 ms | 729 ms | 0.56 (0.55 to 0.58) | Blood | 0.99 |
| 1000 pods: memory then | 156 MB | 129 MB | 0.82 (0.76 to 0.86) | Blood | 1.05 |
| 1000 pods: CPU per second at rest | 9.48 ms | 12.9 ms | 1.36 (1.02 to 1.75) | even | 1.07 |
| 1000 pods: 20,000 changes | 2,136 ms | 1,109 ms | 0.52 (0.51 to 0.60) | Blood | 1.00 |
| 1000 pods: CPU for them | 1,704 ms | 704 ms | 0.41 (0.40 to 0.42) | Blood | 1.00 |
| 1000 pods: memory after them | 173 MB | 130 MB | 0.75 (0.74 to 0.79) | Blood | 0.99 |
| 10000 pods: start until the window is on the screen | 307 ms | 240 ms | 0.78 (0.72 to 0.81) | Blood | 0.99 |
| 10000 pods: start until all is still | 1,924 ms | 1,244 ms | 0.65 (0.53 to 0.66) | Blood | 1.00 |
| 10000 pods: CPU until then | 2,002 ms | 926 ms | 0.46 (0.45 to 0.47) | Blood | 1.00 |
| 10000 pods: memory then | 201 MB | 170 MB | 0.85 (0.82 to 0.93) | Blood | 1.02 |
| 10000 pods: CPU per second at rest | 8.14 ms | 11.4 ms | 1.41 (0.91 to 1.57) | even | 1.04 |
| 10000 pods: 20,000 changes | 2,225 ms | 1,116 ms | 0.50 (0.43 to 0.56) | Blood | 0.97 |
| 10000 pods: CPU for them | 1,796 ms | 762 ms | 0.42 (0.41 to 0.43) | Blood | 0.98 |
| 10000 pods: memory after them | 223 MB | 183 MB | 0.82 (0.78 to 0.90) | Blood | 1.09 |
