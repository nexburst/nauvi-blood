# Benchmark results

nauvi v0.5.0 in Rust against this port in Blood 0.0.25, on one Apple M2 Pro with macOS 27.3.1. Written by `bench/report.py`; [../README.md](../README.md) says how to run it again.

Each number is a median. Both programs run in turns, in random order, and do the same work on the same input. In brackets: the 95% interval of the ratio. "Better" is "even" when the interval comes within 3% of 1. The last column is Rust against itself: it shows how far chance alone moves a ratio.

## 1. Core library

The library alone, in one process, without network. The outputs are byte for byte the same.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| parse pods-100.json | 3.62 ms | 0.64 ms | 0.18 (0.17 to 0.18) | Blood | 1.00 |
| table pods-100.json | 6.51 ms | 1.29 ms | 0.20 (0.20 to 0.20) | Blood | 1.00 |
| wide pods-100.json | 8.20 ms | 1.36 ms | 0.17 (0.17 to 0.17) | Blood | 1.00 |
| yaml pods-100.json | 14.3 ms | 9.83 ms | 0.69 (0.68 to 0.69) | Blood | 1.00 |
| json pods-100.json | 6.69 ms | 6.18 ms | 0.92 (0.92 to 0.93) | Blood | 1.00 |
| problems pods-100.json | 5.96 ms | 0.78 ms | 0.13 (0.13 to 0.13) | Blood | 1.00 |
| parse pods-1000.json | 40.3 ms | 6.57 ms | 0.16 (0.16 to 0.16) | Blood | 1.00 |
| table pods-1000.json | 71.7 ms | 13.2 ms | 0.18 (0.18 to 0.19) | Blood | 1.00 |
| wide pods-1000.json | 88.3 ms | 13.7 ms | 0.16 (0.15 to 0.16) | Blood | 1.00 |
| yaml pods-1000.json | 160 ms | 106 ms | 0.66 (0.65 to 0.67) | Blood | 1.00 |
| json pods-1000.json | 80.8 ms | 67.6 ms | 0.84 (0.83 to 0.85) | Blood | 1.00 |
| problems pods-1000.json | 63.8 ms | 8.08 ms | 0.13 (0.12 to 0.13) | Blood | 1.01 |
| parse pods-10000.json | 446 ms | 89.4 ms | 0.20 (0.20 to 0.21) | Blood | 0.99 |
| table pods-10000.json | 786 ms | 168 ms | 0.21 (0.21 to 0.22) | Blood | 1.00 |
| wide pods-10000.json | 950 ms | 170 ms | 0.18 (0.17 to 0.18) | Blood | 1.00 |
| yaml pods-10000.json | 1,795 ms | 1,149 ms | 0.64 (0.63 to 0.67) | Blood | 0.97 |
| json pods-10000.json | 913 ms | 789 ms | 0.86 (0.82 to 0.88) | Blood | 1.00 |
| problems pods-10000.json | 686 ms | 108 ms | 0.16 (0.15 to 0.16) | Blood | 0.99 |
| redact manifest-200.yaml | 4.95 ms | 4.29 ms | 0.87 (0.85 to 0.87) | Blood | 1.00 |
| kubeconfig kubeconfig-300.yaml | 3.74 ms | 1.35 ms | 0.36 (0.36 to 0.36) | Blood | 1.00 |

Peak memory of the process:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| parse pods-100.json | 12.4 MB | 6.16 MB | 0.50 (0.49 to 0.50) | Blood | 1.00 |
| table pods-100.json | 13.4 MB | 7.03 MB | 0.53 (0.52 to 0.53) | Blood | 1.00 |
| wide pods-100.json | 13.4 MB | 6.84 MB | 0.51 (0.51 to 0.51) | Blood | 1.00 |
| yaml pods-100.json | 22.3 MB | 12.7 MB | 0.57 (0.51 to 0.57) | Blood | 1.01 |
| json pods-100.json | 16.7 MB | 13.0 MB | 0.78 (0.76 to 0.79) | Blood | 0.99 |
| problems pods-100.json | 13.0 MB | 6.53 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| parse pods-1000.json | 81.3 MB | 40.7 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| table pods-1000.json | 83.6 MB | 43.3 MB | 0.52 (0.52 to 0.52) | Blood | 1.00 |
| wide pods-1000.json | 83.1 MB | 42.6 MB | 0.51 (0.51 to 0.51) | Blood | 1.00 |
| yaml pods-1000.json | 191 MB | 123 MB | 0.64 (0.64 to 0.65) | Blood | 1.00 |
| json pods-1000.json | 146 MB | 133 MB | 0.91 (0.90 to 0.91) | Blood | 1.00 |
| problems pods-1000.json | 82.0 MB | 41.3 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| parse pods-10000.json | 770 MB | 387 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| table pods-10000.json | 788 MB | 404 MB | 0.51 (0.51 to 0.51) | Blood | 1.00 |
| wide pods-10000.json | 781 MB | 401 MB | 0.51 (0.51 to 0.51) | Blood | 1.00 |
| yaml pods-10000.json | 1,803 MB | 989 MB | 0.55 (0.46 to 0.59) | Blood | 0.94 |
| json pods-10000.json | 1,152 MB | 1,091 MB | 0.95 (0.77 to 0.95) | Blood | 1.00 |
| problems pods-10000.json | 771 MB | 388 MB | 0.50 (0.50 to 0.50) | Blood | 1.00 |
| redact manifest-200.yaml | 5.41 MB | 3.61 MB | 0.67 (0.67 to 0.67) | Blood | 1.00 |
| kubeconfig kubeconfig-300.yaml | 6.81 MB | 8.22 MB | 1.21 (1.20 to 1.21) | Rust | 1.00 |

## 2. Command line

Whole runs, from start to exit. The binary is 19.7 MB in Rust and 5.1 MB in Blood. "kind" is a real cluster on this machine, the rest a server with recorded answers.

Time:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 4.24 ms | 1.92 ms | 0.45 (0.45 to 0.46) | Blood | 1.01 |
| `--help` | 4.61 ms | 1.95 ms | 0.42 (0.41 to 0.45) | Blood | 0.94 |
| `completions zsh` | 5.38 ms | 2.09 ms | 0.39 (0.36 to 0.41) | Blood | 0.96 |
| `get pods, 100` | 17.3 ms | 6.69 ms | 0.39 (0.38 to 0.40) | Blood | 1.00 |
| `get pods, 1000` | 95.9 ms | 24.5 ms | 0.26 (0.25 to 0.26) | Blood | 1.00 |
| `get pods, 10000` | 891 ms | 214 ms | 0.24 (0.23 to 0.25) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 192 ms | 120 ms | 0.63 (0.61 to 0.64) | Blood | 1.01 |
| `get pods -o json, 1000` | 109 ms | 85.1 ms | 0.78 (0.77 to 0.79) | Blood | 0.98 |
| `problems, 1000` | 91.7 ms | 16.9 ms | 0.18 (0.18 to 0.19) | Blood | 1.00 |
| `kind: get pods` | 26.2 ms | 18.9 ms | 0.72 (0.67 to 0.78) | Blood | 1.01 |
| `kind: describe pod` | 25.3 ms | 18.3 ms | 0.72 (0.69 to 0.75) | Blood | 0.96 |
| `kind: yaml deployment` | 22.5 ms | 16.0 ms | 0.71 (0.69 to 0.74) | Blood | 1.02 |
| `kind: logs` | 12.0 ms | 9.99 ms | 0.83 (0.66 to 1.13) | even | 0.97 |
| `kind: top pods` | 14.6 ms | 9.83 ms | 0.67 (0.59 to 0.97) | Blood | 1.02 |
| `kind: exec` | 24.2 ms | 21.7 ms | 0.89 (0.78 to 0.96) | Blood | 1.03 |

CPU:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 3.42 ms | 1.43 ms | 0.42 (0.41 to 0.43) | Blood | 1.00 |
| `--help` | 3.49 ms | 1.47 ms | 0.42 (0.41 to 0.43) | Blood | 1.01 |
| `completions zsh` | 4.87 ms | 1.58 ms | 0.32 (0.30 to 0.34) | Blood | 0.97 |
| `get pods, 100` | 16.7 ms | 4.46 ms | 0.27 (0.26 to 0.28) | Blood | 1.01 |
| `get pods, 1000` | 95.0 ms | 21.4 ms | 0.23 (0.22 to 0.23) | Blood | 1.00 |
| `get pods, 10000` | 886 ms | 206 ms | 0.23 (0.22 to 0.24) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 189 ms | 116 ms | 0.61 (0.60 to 0.62) | Blood | 1.01 |
| `get pods -o json, 1000` | 107 ms | 81.7 ms | 0.76 (0.75 to 0.78) | Blood | 0.99 |
| `problems, 1000` | 89.0 ms | 14.6 ms | 0.16 (0.16 to 0.17) | Blood | 1.00 |
| `kind: get pods` | 23.0 ms | 5.97 ms | 0.26 (0.25 to 0.27) | Blood | 0.98 |
| `kind: describe pod` | 20.8 ms | 5.69 ms | 0.27 (0.27 to 0.28) | Blood | 1.02 |
| `kind: yaml deployment` | 19.9 ms | 5.38 ms | 0.27 (0.27 to 0.28) | Blood | 1.03 |
| `kind: logs` | 7.12 ms | 4.76 ms | 0.67 (0.64 to 0.72) | Blood | 0.97 |
| `kind: top pods` | 7.01 ms | 5.13 ms | 0.73 (0.71 to 0.76) | Blood | 1.05 |
| `kind: exec` | 6.72 ms | 4.50 ms | 0.67 (0.64 to 0.68) | Blood | 1.02 |

Peak memory:

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| `--version` | 6.16 MB | 2.52 MB | 0.41 (0.41 to 0.41) | Blood | 1.00 |
| `--help` | 6.38 MB | 2.69 MB | 0.42 (0.42 to 0.42) | Blood | 1.00 |
| `completions zsh` | 7.75 MB | 2.66 MB | 0.34 (0.34 to 0.34) | Blood | 1.00 |
| `get pods, 100` | 21.7 MB | 9.11 MB | 0.42 (0.42 to 0.42) | Blood | 1.00 |
| `get pods, 1000` | 105 MB | 45.5 MB | 0.44 (0.44 to 0.44) | Blood | 1.00 |
| `get pods, 10000` | 935 MB | 490 MB | 0.52 (0.52 to 0.52) | Blood | 1.00 |
| `get pods -o yaml, 1000` | 230 MB | 103 MB | 0.45 (0.45 to 0.45) | Blood | 1.00 |
| `get pods -o json, 1000` | 177 MB | 120 MB | 0.68 (0.67 to 0.68) | Blood | 1.00 |
| `problems, 1000` | 103 MB | 36.3 MB | 0.35 (0.35 to 0.36) | Blood | 1.00 |
| `kind: get pods` | 15.1 MB | 6.33 MB | 0.42 (0.42 to 0.42) | Blood | 1.00 |
| `kind: describe pod` | 14.4 MB | 5.94 MB | 0.41 (0.41 to 0.41) | Blood | 1.00 |
| `kind: yaml deployment` | 13.3 MB | 5.77 MB | 0.43 (0.43 to 0.43) | Blood | 1.00 |
| `kind: logs` | 10.1 MB | 4.62 MB | 0.46 (0.46 to 0.46) | Blood | 1.00 |
| `kind: top pods` | 10.6 MB | 4.63 MB | 0.44 (0.44 to 0.44) | Blood | 1.00 |
| `kind: exec` | 10.4 MB | 4.73 MB | 0.46 (0.46 to 0.46) | Blood | 1.00 |

## 3. Backend of the app

Without its window. The original writes each batch of rows as JSON for its web view, and that is in its time; the port has no second process to write for.

| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |
|---|--:|--:|--:|---|--:|
| 1000 pods: connect and discover | 6.12 ms | 5.88 ms | 0.96 (0.89 to 1.02) | even | 1.03 |
| 1000 pods: then the first rows | 98.4 ms | 30.1 ms | 0.31 (0.30 to 0.31) | Blood | 1.01 |
| 1000 pods: 20,000 changes | 1,404 ms | 457 ms | 0.33 (0.33 to 0.34) | Blood | 0.97 |
| 1000 pods: CPU of all of it | 1,423 ms | 361 ms | 0.25 (0.25 to 0.26) | Blood | 1.00 |
| 1000 pods: memory after it | 11.6 MB | 26.2 MB | 2.26 (2.18 to 2.32) | Rust | 1.01 |
| 10000 pods: connect and discover | 6.37 ms | 6.40 ms | 1.01 (0.86 to 1.33) | even | 0.94 |
| 10000 pods: then the first rows | 751 ms | 184 ms | 0.24 (0.24 to 0.25) | Blood | 1.03 |
| 10000 pods: 20,000 changes | 1,356 ms | 487 ms | 0.36 (0.34 to 0.37) | Blood | 0.98 |
| 10000 pods: CPU of all of it | 2,107 ms | 534 ms | 0.25 (0.25 to 0.26) | Blood | 1.00 |
| 10000 pods: memory after it | 41.9 MB | 32.4 MB | 0.77 (0.75 to 0.83) | Blood | 1.02 |
| one connected cluster at rest | 5.13 MB | 2.38 MB | 0.46 (0.46 to 0.47) | Blood | 1.00 |
| each further cluster | 1.05 MB | 0.27 MB | 0.26 (0.25 to 0.28) | Blood | 0.92 |
