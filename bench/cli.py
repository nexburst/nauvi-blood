"""Layer 2, the command line: whole runs of both programs, against recorded answers and, with a
kubeconfig, against a real cluster.

    cli.py RUST_NAUVI BLOOD_NAUVI DATA_DIR [OUT.json] [KIND_KUBECONFIG]     (ROUNDS=20, ONLY=regex)

Fails when a command does not exit 0 in both, or when the two print different text."""
import json, os, re, subprocess, sys, tempfile
import data, measure
from server import Server

ROUNDS = int(os.environ.get("ROUNDS", 20))
# (name, where, arguments, whether the text may change between two runs)
CASES = [
    ("--version", "none", ["--version"], False),
    ("--help", "none", ["--help"], False),
    ("completions zsh", "none", ["completions", "zsh"], False),
    ("get pods, 100", "100", ["get", "pods", "-A"], False),
    ("get pods, 1000", "1000", ["get", "pods", "-A"], False),
    ("get pods, 10000", "10000", ["get", "pods", "-A"], False),
    ("get pods -o yaml, 1000", "1000", ["get", "pods", "-A", "-o", "yaml"], False),
    ("get pods -o json, 1000", "1000", ["get", "pods", "-A", "-o", "json"], False),
    ("problems, 1000", "1000", ["problems"], False),
    ("kind: get pods", "kind", ["get", "pods", "-A"], True),
    ("kind: describe pod", "kind", ["describe", "pod", "multi", "-n", "demo"], True),
    ("kind: yaml deployment", "kind", ["yaml", "deployment/web", "-n", "demo"], True),
    ("kind: logs", "kind", ["logs", "multi", "-n", "demo", "-c", "app", "--tail", "100"], True),
    ("kind: top pods", "kind", ["top", "pods"], True),
    ("kind: exec", "kind", ["exec", "multi", "-n", "demo", "-c", "app", "--", "true"], True),
]


def main(rust, blood, folder, out=None, kind=None):
    files, rows, servers = data.write(folder), [], {}
    programs = {"rust": os.path.abspath(rust), "blood": os.path.abspath(blood), "rust again": os.path.abspath(rust)}
    print("binary       " + "  ".join(f"{p} {os.path.getsize(programs[p]) / 1e6:.2f} MB" for p in ("rust", "blood")))
    with tempfile.TemporaryDirectory() as tmp:
        for name, where, args, live in CASES:
            if not re.search(os.environ.get("ONLY", ""), name) or (where == "kind" and not kind):
                continue
            env = {"HOME": tmp, "PATH": "/usr/bin:/bin", "KUBECONFIG": f"{tmp}/none"}
            if where == "kind":
                env["KUBECONFIG"] = os.path.abspath(kind)
            elif where != "none":
                if where not in servers:
                    servers[where] = Server({"/api/v1/pods": open(files[f"pods-{where}.json"], "rb").read()}).kubeconfig(f"{tmp}/{where}")
                env["KUBECONFIG"] = servers[where]
            said = [subprocess.run([programs[p], *args], env=env, capture_output=True) for p in ("rust", "blood")]
            if any(r.returncode for r in said) or (not live and said[0].stdout != said[1].stdout):
                sys.exit(f"{name}: exits {said[0].returncode} and {said[1].returncode}, or the texts differ\n{said[0].stderr[:300]}\n{said[1].stderr[:300]}")

            def run(p):
                r = measure.once([programs[p], *args], env)
                if r["code"]:
                    sys.exit(f"{p} {name}: exit {r['code']}")
                return r

            got = measure.turns(ROUNDS, list(programs), run)
            row = {"case": name, "rounds": ROUNDS, **{f: measure.summary(got, f) for f in ("wall", "cpu", "rss")}}
            rows.append(row)
            w, c, m = row["wall"], row["cpu"], row["rss"]
            print(f"{name:<24} wall {w['rust']:8.1f} / {w['blood']:8.1f} ms  blood/rust {w['ratio']:.2f} [{w['low']:.2f}, {w['high']:.2f}]  rust/rust {w['control']:.3f}"
                  f"  cpu {c['rust']:7.1f} / {c['blood']:7.1f} ms  memory {m['rust']:6.1f} / {m['blood']:6.1f} MB", flush=True)
    if out:
        json.dump({"size": {p: os.path.getsize(programs[p]) for p in ("rust", "blood")}, "rows": rows}, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
