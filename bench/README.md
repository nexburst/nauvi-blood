# Benchmarks

Four layers, each a script that runs the Rust original and this port in turns, in random order, and a second copy of the Rust one as control.
Results: [results/README.md](results/README.md).

| Layer | Script | What it compares |
|---|---|---|
| 1 | `core.py` | the core library alone: parsing pods, the table, YAML, JSON, problems, hiding secrets in a Helm manifest, reading a kubeconfig |
| 2 | `cli.py` | whole commands: time, CPU, peak memory, size of the binary |
| 3 | `backend.py` | the app without its window: connect, first rows, 20,000 changes, memory per cluster at rest |
| 4 | `app.py` | the whole app: window, table, changes, memory. **It opens windows on your screen** |

Layers 1 and 2 stop when the two do not print the same bytes, so a speed that comes from doing less does not count.

## Run them again

```sh
scripts/app.sh
scripts/blood build --release bench -o target/release/bench
bench/build-rust.sh NAUVI_SOURCE WORK_DIR           # needs cargo; the source of nauvi v0.5.0
RUST=WORK_DIR/target/release/examples

mkdir -p target/bench-data
python3 bench/core.py    $RUST/core_bench    target/release/bench target/bench-data bench/results/core.json
python3 bench/cli.py     RUST_NAUVI          target/nauvi         target/bench-data bench/results/cli.json     KIND_KUBECONFIG
python3 bench/backend.py $RUST/backend_bench target/release/bench target/bench-data bench/results/backend.json KIND_KUBECONFIG
python3 bench/app.py     RUST.app            target/nauvi.app     target/bench-data bench/results/app.json
python3 bench/report.py
```

`RUST_NAUVI` is the official v0.5.0 command line and `RUST.app` the official app. `ROUNDS=5 ONLY='parse|table'` makes a short run.
Leave the kubeconfig out to skip the cases on a real cluster.

## What to know when you read the numbers

- The two do not parse JSON the same way. The port keeps one flat buffer with positions; the original builds a tree of objects (`serde_json::Value`).
  A good part of the lead in layers 1 to 3 comes from that choice, not from the language.
- The original's backend writes every batch of rows as JSON for its web view. The port draws in the same process, so it has nothing to write.
- Blood loses on the memory of a watch over 1,000 pods (26 against 12 MB). `vmmap` says 19 MB of it is freed: macOS keeps a few large blocks for
  the next request, and the port reads the list into one large block where the original makes many small ones. It does not grow with more changes
  (measured up to 150,000), and with 10,000 pods the order is the other way round.
- `backend_bench.rs` and `core_bench.rs` call the original's own library, built with its own release profile (full LTO, one codegen unit).
- The app (layer 4) moves more from one run to another than the rest: the same build of the port took 582 ms of CPU to start in one run and 732 ms in
  another a few hours later, 113 and 138 MB, while the original stayed within 10%. Compare only what one run measured side by side.
- One machine, macOS on Apple silicon. Nothing here says how either does on Linux or Windows.
