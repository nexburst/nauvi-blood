"""Layer 3, the backend of the app without its window.

    backend.py RUST_BACKEND_BENCH BLOOD_BENCH DATA_DIR [OUT.json] [KIND_KUBECONFIG]     (ROUNDS=20, ONLY=regex)

- watch: connect and discover, the first rows of a pod table, then a burst of changes sent as fast as
  the server can (recorded answers, bench/server.py). The original writes each batch as the JSON its
  webview gets; the port has no second process to write for.
- idle: the memory of each further cluster that is connected and at rest, over TLS (kind).
Memory is what macOS counts for the process (its "footprint", which Activity Monitor shows)."""
import ctypes, json, os, re, statistics, subprocess, sys, tempfile, time
import data, measure
from server import Server

ROUNDS = int(os.environ.get("ROUNDS", 20))
BURST = int(os.environ.get("BURST", 20000))
libproc = ctypes.CDLL("/usr/lib/libproc.dylib")


def footprint(pid):
    """(footprint MB, CPU ms) of a running process: ri_phys_footprint, ri_user_time + ri_system_time."""
    info = (ctypes.c_uint64 * 40)()  # struct rusage_info_v2: 16 bytes of uuid, then 64-bit fields
    if libproc.proc_pid_rusage(pid, 2, ctypes.byref(info)):
        raise OSError("proc_pid_rusage")
    ticks = mach_ticks()
    return info[9] / (1 << 20), (info[2] + info[3]) * ticks / 1e6


def mach_ticks():
    base = (ctypes.c_uint32 * 2)()
    ctypes.CDLL(None).mach_timebase_info(ctypes.byref(base))
    return base[0] / base[1]


def play(cmd, env, until):
    """Runs a program until it prints `until`, lets it rest for a second, and measures it."""
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    marks = {}
    for line in p.stdout:
        name, _, n = line.partition(" ")
        marks[name] = int(n) / 1e6
        if name == until:
            break
    else:
        sys.exit(f"{cmd}: ended early\n{p.stderr.read()[:500]}")
    time.sleep(1)
    marks["footprint"], marks["cpu"] = footprint(p.pid)
    p.kill()
    p.wait()
    return marks


def show(name, r, unit):
    print(f"{name:<34} rust {r['rust']:9.1f}  blood {r['blood']:9.1f} {unit:<3} blood/rust {r['ratio']:.2f} [{r['low']:.2f}, {r['high']:.2f}]  rust/rust {r['control']:.3f}", flush=True)


def main(rust, blood, folder, out=None, kind=None):
    files, rows = data.write(folder), []
    programs = {"rust": [rust, "watch"], "blood": [blood, "backend-watch"], "rust again": [rust, "watch"]}
    with tempfile.TemporaryDirectory() as tmp:
        env = {"HOME": tmp, "PATH": "/usr/bin:/bin"}
        for n in (1000, 10000):
            if not re.search(os.environ.get("ONLY", ""), f"watch {n}"):
                continue
            server = Server({"/api/v1/pods": open(files[f"pods-{n}.json"], "rb").read()}, burst=BURST)
            env["KUBECONFIG"] = server.kubeconfig(f"{tmp}/{n}")

            def run(p):
                m = play([*programs[p], "bench"], env, "batches")
                return {"discover": m["discovered"], "rows": m[f"rows{n}"] - m["discovered"], "burst": m["last"] - m[f"rows{n}"], "cpu": m["cpu"], "footprint": m["footprint"]}

            got = measure.turns(max(ROUNDS // 2, 3) if n > 1000 else ROUNDS, list(programs), run)
            server.stop()
            row = {"case": f"watch {n}", "burst": BURST, "rounds": len(got["rust"]), **{f: measure.summary(got, f) for f in got["rust"][0]}}
            rows.append(row)
            for f, label, unit in (("discover", "connect and discover", "ms"), ("rows", "first rows", "ms"), ("burst", f"{BURST} changes", "ms"), ("cpu", "CPU of all of it", "ms"), ("footprint", "memory after it", "MB")):
                show(f"{n} pods: {label}", row[f], unit)
        if kind and re.search(os.environ.get("ONLY", ""), "idle"):
            text = open(kind).read()
            g = lambda k: re.search(k + r": (\S+)", text).group(1)
            env["KUBECONFIG"] = f"{tmp}/six"
            open(env["KUBECONFIG"], "w").write("apiVersion: v1\nkind: Config\ncurrent-context: c1\n"
                f"clusters: [{{name: k, cluster: {{server: \"{g('server')}\", certificate-authority-data: {g('certificate-authority-data')}}}}}]\n"
                f"users: [{{name: k, user: {{client-certificate-data: {g('client-certificate-data')}, client-key-data: {g('client-key-data')}}}}}]\n"
                "contexts:\n" + "".join(f"- {{name: c{i}, context: {{cluster: k, user: k}}}}\n" for i in range(1, 7)))
            idle = {"rust": [rust, "idle"], "blood": [blood, "backend-idle"], "rust again": [rust, "idle"]}

            def run_idle(p):
                one, six = (play([*idle[p], n], env, "held")["footprint"] for n in "16")
                return {"first": one, "each": (six - one) / 5}

            got = measure.turns(max(ROUNDS // 2, 3), list(idle), run_idle)
            row = {"case": "idle", "rounds": len(got["rust"]), **{f: measure.summary(got, f) for f in ("first", "each")}}
            rows.append(row)
            show("idle: one cluster", row["first"], "MB")
            show("idle: each further cluster", row["each"], "MB")
    if out:
        json.dump(rows, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
