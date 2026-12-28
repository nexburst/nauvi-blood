# Benchmark results

nauvi v0.5.0 in Rust against this port in Blood 0.0.25, on one Apple M2 Pro with macOS 27.3.1. Written by `bench/report.py`; [../README.md](../README.md) says how to run it again.

Each number is a median. Both programs run in turns, in random order, and do the same work on the same input. In brackets: the 95% interval of the ratio. "Better" is "even" when the interval comes within 3% of 1. The last column is Rust against itself: it shows how far chance alone moves a ratio.

## 1. Core library

The library alone, in one process, without network. The outputs are byte for byte the same.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| parse pods-100.json | 3.50 ms | 0.62 ms | 0.18 (0.18 to 0.18) | Blood | 1.00 |
| table pods-100.json | 6.33 ms | 1.26 ms | 0.20 (0.20 to 0.20) | Blood | 1.00 |
| wide pods-100.json | 7.94 ms | 1.33 ms | 0.17 (0.17 to 0.17) | Blood | 1.00 |
| yaml pods-100.json | 13.8 ms | 9.50 ms | 0.69 (0.69 to 0.69) | Blood | 1.00 |
| json pods-100.json | 6.51 ms | 6.01 ms | 0.92 (0.91 to 0.95) | Blood | 1.00 |
| problems pods-100.json | 5.78 ms | 0.76 ms | 0.13 (0.13 to 0.13) | Blood | 1.00 |
| parse pods-1000.json | 39.0 ms | 6.45 ms | 0.17 (0.16 to 0.17) | Blood | 1.00 |
| table pods-1000.json | 69.6 ms | 12.8 ms | 0.18 (0.18 to 0.19) | Blood | 1.00 |
| wide pods-1000.json | 85.6 ms | 13.4 ms | 0.16 (0.16 to 0.16) | Blood | 1.00 |
| yaml pods-1000.json | 156 ms | 102 ms | 0.66 (0.65 to 0.66) | Blood | 1.00 |
| json pods-1000.json | 79.7 ms | 65.9 ms | 0.83 (0.82 to 0.83) | Blood | 0.99 |
| problems pods-1000.json | 62.0 ms | 7.91 ms | 0.13 (0.13 to 0.13) | Blood | 1.01 |
| parse pods-10000.json | 446 ms | 90.3 ms | 0.20 (0.19 to 0.21) | Blood | 1.00 |
| table pods-10000.json | 761 ms | 163 ms | 0.21 (0.21 to 0.22) | Blood | 0.99 |
| wide pods-10000.json | 920 ms | 164 ms | 0.18 (0.17 to 0.18) | Blood | 1.00 |
| yaml pods-10000.json | 1,727 ms | 1,109 ms | 0.64 (0.63 to 0.66) | Blood | 0.98 |
| json pods-10000.json | 921 ms | 772 ms | 0.84 (0.81 to 0.87) | Blood | 0.97 |
| problems pods-10000.json | 660 ms | 103 ms | 0.16 (0.15 to 0.16) | Blood | 0.99 |
| redact manifest-200.yaml | 4.87 ms | 4.13 ms | 0.85 (0.84 to 0.85) | Blood | 1.00 |
| kubeconfig kubeconfig-300.yaml | 3.73 ms | 1.31 ms | 0.35 (0.35 to 0.35) | Blood | 1.00 |

Peak memory of the process:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| parse pods-100.json | 12.5 MB | 6.23 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| table pods-100.json | 13.4 MB | 7.00 MB | 0.52 (0.52 to 0.53) | Blood | 1.00 |
| wide pods-100.json | 13.4 MB | 6.86 MB | 0.51 (0.51 to 0.51) | Blood | 1.00 |
| yaml pods-100.json | 27.2 MB | 12.6 MB | 0.46 (0.46 to 0.57) | Blood | 0.82 |
| json pods-100.json | 16.5 MB | 12.9 MB | 0.78 (0.78 to 0.80) | Blood | 1.04 |
| problems pods-100.json | 13.0 MB | 6.55 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| parse pods-1000.json | 81.2 MB | 40.8 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| table pods-1000.json | 83.6 MB | 43.2 MB | 0.52 (0.52 to 0.52) | Blood | 1.00 |
| wide pods-1000.json | 83.1 MB | 42.7 MB | 0.51 (0.51 to 0.51) | Blood | 1.00 |
| yaml pods-1000.json | 191 MB | 123 MB | 0.64 (0.64 to 0.65) | Blood | 1.00 |
| json pods-1000.json | 146 MB | 133 MB | 0.91 (0.91 to 0.91) | Blood | 1.00 |
| problems pods-1000.json | 82.0 MB | 41.4 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| parse pods-10000.json | 770 MB | 387 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| table pods-10000.json | 787 MB | 404 MB | 0.51 (0.51 to 0.51) | Blood | 1.00 |
| wide pods-10000.json | 781 MB | 401 MB | 0.51 (0.51 to 0.51) | Blood | 1.00 |
| yaml pods-10000.json | 1,673 MB | 989 MB | 0.59 (0.59 to 0.59) | Blood | 1.01 |
| json pods-10000.json | 1,473 MB | 1,091 MB | 0.74 (0.65 to 0.96) | Blood | 0.78 |
| problems pods-10000.json | 771 MB | 388 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| redact manifest-200.yaml | 5.41 MB | 3.66 MB | 0.68 (0.68 to 0.68) | Blood | 1.00 |
| kubeconfig kubeconfig-300.yaml | 6.81 MB | 8.16 MB | 1.20 (1.19 to 1.20) | Rust | 1.00 |

## 2. Command line

Whole runs, from start to exit. The binary is 19.7 MB in Rust and 5.1 MB in Blood. "kind" is a real cluster on this machine, the rest a server with recorded answers.

Time:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 4.30 ms | 1.90 ms | 0.44 (0.42 to 0.48) | Blood | 0.99 |
| `--help` | 4.31 ms | 1.89 ms | 0.44 (0.42 to 0.44) | Blood | 0.99 |
| `completions zsh` | 4.95 ms | 1.89 ms | 0.38 (0.37 to 0.39) | Blood | 1.01 |
| `get pods, 100` | 16.7 ms | 6.61 ms | 0.40 (0.39 to 0.41) | Blood | 1.00 |
| `get pods, 1000` | 93.3 ms | 23.7 ms | 0.25 (0.25 to 0.26) | Blood | 0.99 |
| `get pods, 10000` | 869 ms | 206 ms | 0.24 (0.23 to 0.24) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 184 ms | 116 ms | 0.63 (0.62 to 0.64) | Blood | 1.01 |
| `get pods -o json, 1000` | 106 ms | 83.2 ms | 0.79 (0.78 to 0.80) | Blood | 1.00 |
| `problems, 1000` | 88.5 ms | 16.6 ms | 0.19 (0.18 to 0.19) | Blood | 1.00 |
| `kind: get pods` | 25.6 ms | 18.1 ms | 0.70 (0.67 to 0.77) | Blood | 1.03 |
| `kind: describe pod` | 23.6 ms | 17.9 ms | 0.76 (0.68 to 0.81) | Blood | 1.04 |
| `kind: yaml deployment` | 22.0 ms | 16.0 ms | 0.73 (0.68 to 0.78) | Blood | 1.04 |
| `kind: logs` | 11.5 ms | 9.11 ms | 0.79 (0.59 to 0.88) | Blood | 0.99 |
| `kind: top pods` | 14.5 ms | 12.4 ms | 0.86 (0.76 to 0.95) | Blood | 0.99 |
| `kind: exec` | 24.3 ms | 20.6 ms | 0.85 (0.78 to 0.96) | Blood | 1.04 |

CPU:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 3.57 ms | 1.47 ms | 0.41 (0.40 to 0.46) | Blood | 0.99 |
| `--help` | 3.50 ms | 1.46 ms | 0.42 (0.41 to 0.42) | Blood | 1.01 |
| `completions zsh` | 4.61 ms | 1.44 ms | 0.31 (0.31 to 0.32) | Blood | 0.97 |
| `get pods, 100` | 16.3 ms | 4.44 ms | 0.27 (0.27 to 0.28) | Blood | 1.00 |
| `get pods, 1000` | 92.6 ms | 20.8 ms | 0.22 (0.22 to 0.23) | Blood | 0.99 |
| `get pods, 10000` | 864 ms | 199 ms | 0.23 (0.22 to 0.23) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 182 ms | 113 ms | 0.62 (0.61 to 0.63) | Blood | 1.01 |
| `get pods -o json, 1000` | 104 ms | 79.7 ms | 0.76 (0.76 to 0.78) | Blood | 1.00 |
| `problems, 1000` | 86.6 ms | 14.2 ms | 0.16 (0.16 to 0.17) | Blood | 1.00 |
| `kind: get pods` | 23.4 ms | 5.86 ms | 0.25 (0.23 to 0.27) | Blood | 0.97 |
| `kind: describe pod` | 20.9 ms | 5.61 ms | 0.27 (0.25 to 0.28) | Blood | 0.98 |
| `kind: yaml deployment` | 20.0 ms | 5.37 ms | 0.27 (0.26 to 0.27) | Blood | 1.02 |
| `kind: logs` | 6.56 ms | 4.49 ms | 0.69 (0.67 to 0.71) | Blood | 1.00 |
| `kind: top pods` | 6.93 ms | 4.62 ms | 0.67 (0.62 to 0.74) | Blood | 1.00 |
| `kind: exec` | 6.56 ms | 4.48 ms | 0.68 (0.65 to 0.70) | Blood | 1.02 |

Peak memory:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 6.17 MB | 2.55 MB | 0.41 (0.41 to 0.41) | Blood | 1.00 |
| `--help` | 6.39 MB | 2.73 MB | 0.43 (0.43 to 0.43) | Blood | 1.00 |
| `completions zsh` | 7.70 MB | 2.67 MB | 0.35 (0.35 to 0.35) | Blood | 1.00 |
| `get pods, 100` | 21.7 MB | 9.06 MB | 0.42 (0.42 to 0.42) | Blood | 1.00 |
| `get pods, 1000` | 105 MB | 45.5 MB | 0.43 (0.43 to 0.43) | Blood | 1.00 |
| `get pods, 10000` | 934 MB | 490 MB | 0.52 (0.52 to 0.52) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 230 MB | 103 MB | 0.45 (0.45 to 0.45) | Blood | 1.00 |
| `get pods -o json, 1000` | 177 MB | 120 MB | 0.68 (0.68 to 0.68) | Blood | 1.01 |
| `problems, 1000` | 102 MB | 36.4 MB | 0.36 (0.35 to 0.36) | Blood | 1.00 |
| `kind: get pods` | 15.2 MB | 6.27 MB | 0.41 (0.41 to 0.42) | Blood | 1.00 |
| `kind: describe pod` | 14.4 MB | 5.83 MB | 0.40 (0.40 to 0.41) | Blood | 1.00 |
| `kind: yaml deployment` | 13.4 MB | 5.66 MB | 0.42 (0.42 to 0.43) | Blood | 1.00 |
| `kind: logs` | 10.1 MB | 4.61 MB | 0.46 (0.46 to 0.46) | Blood | 1.00 |
| `kind: top pods` | 10.6 MB | 4.61 MB | 0.43 (0.43 to 0.44) | Blood | 1.00 |
| `kind: exec` | 10.4 MB | 4.69 MB | 0.45 (0.45 to 0.45) | Blood | 1.00 |

## 3. Backend of the app

Without its window. The original writes each batch of rows as JSON for its web view, and that is in its time; the port has no second process to write for.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| 1000 pods: connect and discover | 6.05 ms | 6.00 ms | 0.99 (0.91 to 1.10) | even | 1.01 |
| 1000 pods: then the first rows | 98.9 ms | 29.3 ms | 0.30 (0.28 to 0.31) | Blood | 1.00 |
| 1000 pods: 20,000 changes | 1,259 ms | 457 ms | 0.36 (0.35 to 0.36) | Blood | 1.00 |
| 1000 pods: CPU of all of it | 1,394 ms | 358 ms | 0.26 (0.25 to 0.26) | Blood | 1.00 |
| 1000 pods: memory after it | 11.8 MB | 26.2 MB | 2.23 (2.18 to 2.32) | Rust | 1.01 |
| 10000 pods: connect and discover | 6.24 ms | 6.43 ms | 1.03 (0.84 to 1.14) | even | 1.02 |
| 10000 pods: then the first rows | 752 ms | 184 ms | 0.25 (0.24 to 0.25) | Blood | 1.01 |
| 10000 pods: 20,000 changes | 1,335 ms | 485 ms | 0.36 (0.35 to 0.37) | Blood | 1.00 |
| 10000 pods: CPU of all of it | 2,097 ms | 536 ms | 0.26 (0.25 to 0.26) | Blood | 1.01 |
| 10000 pods: memory after it | 42.1 MB | 32.2 MB | 0.77 (0.76 to 0.77) | Blood | 1.02 |
| one connected cluster at rest | 5.12 MB | 2.34 MB | 0.46 (0.45 to 0.46) | Blood | 1.01 |
| each further cluster | 1.00 MB | 0.26 MB | 0.26 (0.25 to 0.27) | Blood | 0.97 |

## 4. The whole app with its window

The bundle is 76 MB in Rust and 18 MB in Blood. Memory and CPU count WebKit's processes for the app that started them.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| 1000 pods: start until the window is on the screen | 303 ms | 219 ms | 0.72 (0.68 to 0.76) | Blood | 1.01 |
| 1000 pods: start until all is still | 1,160 ms | 1,535 ms | 1.32 (1.04 to 1.40) | Rust | 0.99 |
| 1000 pods: CPU until then | 1,270 ms | 582 ms | 0.46 (0.43 to 0.48) | Blood | 1.00 |
| 1000 pods: memory then | 169 MB | 113 MB | 0.67 (0.63 to 0.72) | Blood | 1.00 |
| 1000 pods: CPU per second at rest | 8.87 ms | 12.1 ms | 1.37 (0.81 to 1.55) | even | 0.98 |
| 1000 pods: 20,000 changes | 2,167 ms | 1,109 ms | 0.51 (0.50 to 0.53) | Blood | 0.97 |
| 1000 pods: CPU for them | 1,698 ms | 695 ms | 0.41 (0.40 to 0.41) | Blood | 0.99 |
| 1000 pods: memory after them | 171 MB | 114 MB | 0.67 (0.61 to 0.71) | Blood | 1.00 |
| 10000 pods: start until the window is on the screen | 309 ms | 226 ms | 0.73 (0.70 to 0.77) | Blood | 1.00 |
| 10000 pods: start until all is still | 1,976 ms | 1,555 ms | 0.79 (0.66 to 0.82) | Blood | 1.03 |
| 10000 pods: CPU until then | 1,995 ms | 752 ms | 0.38 (0.37 to 0.38) | Blood | 1.02 |
| 10000 pods: memory then | 203 MB | 153 MB | 0.75 (0.72 to 0.80) | Blood | 0.94 |
| 10000 pods: CPU per second at rest | 7.79 ms | 12.2 ms | 1.56 (1.46 to 3.21) | Rust | 1.07 |
| 10000 pods: 20,000 changes | 2,230 ms | 1,119 ms | 0.50 (0.49 to 0.53) | Blood | 0.99 |
| 10000 pods: CPU for them | 1,756 ms | 746 ms | 0.43 (0.41 to 0.43) | Blood | 1.02 |
| 10000 pods: memory after them | 204 MB | 162 MB | 0.79 (0.68 to 0.88) | Blood | 1.01 |
