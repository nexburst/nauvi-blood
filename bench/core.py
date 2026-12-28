"""Layer 1, the core library: the same work on the same bytes in both languages, no network.

    core.py RUST_BENCH BLOOD_BENCH DATA_DIR [OUT.json]     (ROUNDS=20, ONLY=regex)

Every round starts each program afresh, in random order; a program repeats the task and its
median counts. Fails when the two do not print the same bytes."""
import json, os, re, statistics, subprocess, sys, tempfile
import data, measure

ROUNDS = int(os.environ.get("ROUNDS", 20))
CASES = [(t, f"pods-{n}.json", times) for n, times in ((100, 15), (1000, 5), (10000, 1)) for t in ("parse", "table", "wide", "yaml", "json", "problems")]
CASES += [("redact", "manifest-200.yaml", 15), ("kubeconfig", "kubeconfig-300.yaml", 15)]


def main(rust, blood, folder, out=None):
    files, rows = data.write(folder), []
    programs = {"rust": rust, "blood": blood, "rust again": rust}
    with tempfile.TemporaryDirectory() as tmp:
        for task, name, times in CASES:
            if not re.search(os.environ.get("ONLY", ""), f"{task} {name}"):
                continue
            said = {}
            for p in ("rust", "blood"):
                subprocess.run([programs[p], task, files[name], "1", f"{tmp}/{p}"], check=True, stdout=subprocess.DEVNULL)
                said[p] = open(f"{tmp}/{p}", "rb").read()
            if said["rust"] != said["blood"]:
                sys.exit(f"{task} {name}: the outputs differ")

            def run(p):
                r = measure.once([programs[p], task, files[name], str(times)], {}, f"{tmp}/ns")
                if r["code"]:
                    sys.exit(f"{p} {task} {name}: exit {r['code']}")
                r["ms"] = statistics.median(int(x) for x in open(f"{tmp}/ns").read().split()) / 1e6
                return r

            got = measure.turns(ROUNDS if "10000" not in name else max(ROUNDS // 2, 3), list(programs), run)
            time_, rss = measure.summary(got, "ms"), measure.summary(got, "rss")
            rows.append({"task": task, "input": name, "bytes": len(said["blood"]), "ms": time_, "rss": rss, "rounds": len(got["rust"])})
            print(f"{task:<11}{name:<21} rust {time_['rust']:9.2f} ms  blood {time_['blood']:9.2f} ms  blood/rust {time_['ratio']:.2f} [{time_['low']:.2f}, {time_['high']:.2f}]"
                  f"  rust/rust {time_['control']:.3f}  memory {rss['rust']:6.0f} / {rss['blood']:6.0f} MB", flush=True)
    if out:
        json.dump(rows, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
