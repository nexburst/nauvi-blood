"""Layer 2, port-forwards: the memory and the time of many connections through one `port-forward`.

    forwards.py RUST_NAUVI BLOOD_NAUVI KIND_KUBECONFIG [OUT.json]     (ROUNDS=5, CONNECTIONS=100, BYTES="2000 200000")

`off` opens one upgrade per connection, as a server without multiplexing makes both do; `auto` puts all on one. Each
connection sends BYTES to an echo in a pod, reads them back and stays open; then the memory of the program is read.
It makes the namespace nb-forwards and deletes it."""
import itertools, json, os, re, signal, socket, subprocess, sys, tempfile, threading, time
import measure
from backend import footprint

ROUNDS, MANY = int(os.environ.get("ROUNDS", 5)), int(os.environ.get("CONNECTIONS", 100))
SIZES = [int(n) for n in os.environ.get("BYTES", "2000 200000").split()]
POD = """{apiVersion: v1, kind: Pod, metadata: {name: echo, namespace: nb-forwards}, spec: {terminationGracePeriodSeconds: 0, containers: [
{name: echo, image: "busybox:1.36", command: [tcpsvd, -b, "300", -c, "300", 0.0.0.0, "7000", cat], ports: [{containerPort: 7000}]}]}}"""


def run(program, kube, home, mode, size):
    env = {**({"MallocStackLogging": "1"} if "malloc_history" in os.environ.get("LOOK", "") else {}), "HOME": home, "PATH": "/usr/bin:/bin", "KUBECONFIG": kube, "NAUVI_PORT_FORWARD_MULTIPLEX": mode}
    p = subprocess.Popen([program, "port-forward", "-n", "nb-forwards", "echo", "0:7000"], env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    port = 0
    for line in p.stdout:
        port = port or int(re.match(r"Forwarding from 127.0.0.1:(\d+)", line).group(1))
        if "served by" in line:
            break
    said, open_, bad = os.urandom(size), [], []

    def one():
        try:
            s = socket.create_connection(("127.0.0.1", port), 60)
            open_.append(s)
            sender = threading.Thread(target=s.sendall, args=(said,))
            sender.start()
            got = bytearray()
            while len(got) < len(said):
                more = s.recv(65536)
                if not more:
                    break
                got += more
            sender.join()
            if got != said:
                bad.append(len(got))
        except OSError as e:
            bad.append(repr(e))

    start = time.perf_counter()
    threads = [threading.Thread(target=one) for _ in range(MANY)]
    [t.start() for t in threads], [t.join() for t in threads]
    wall = (time.perf_counter() - start) * 1e3
    if bad:
        print(f"{program} {mode}: {len(bad)} connections failed: {bad[:3]}", flush=True)
    time.sleep(1)
    held, cpu = footprint(p.pid)
    if os.environ.get("LOOK"):  # a look inside while it holds them: "heap -s PID"
        print(subprocess.run([a.replace("PID", str(p.pid)) for a in os.environ["LOOK"].split()], capture_output=True, text=True).stdout)
    [s.close() for s in open_]
    p.send_signal(signal.SIGINT)
    _, _, use = os.wait4(p.pid, 0)
    return {"wall": wall, "held": held, "peak": use.ru_maxrss / (1 << 20), "cpu": cpu, "failed": len(bad)}


def main(rust, blood, kube, out=None):
    kube, rows = os.path.abspath(kube), []
    k = lambda *a, **kw: subprocess.run(["kubectl", "--kubeconfig", kube, *a], check=True, capture_output=True, text=True, **kw)
    programs = {"rust": os.path.abspath(rust), "blood": os.path.abspath(blood), "rust again": os.path.abspath(rust)}
    if os.environ.get("ONLY"):
        programs = {os.environ["ONLY"]: programs[os.environ["ONLY"]]}
    try:
        k("delete", "ns", "nb-forwards", "--ignore-not-found")  # one of an earlier run may still be going
        k("create", "ns", "nb-forwards")
        k("apply", "-f", "-", input=POD)
        k("-n", "nb-forwards", "wait", "pod/echo", "--for=condition=Ready", "--timeout=60s")
        with tempfile.TemporaryDirectory() as home:
            for size, mode in itertools.product(SIZES, os.environ.get("MODES", "off auto").split()):
                got = measure.turns(ROUNDS, list(programs), lambda p: run(programs[p], kube, home, "" if mode == "auto" else mode, size))
                if len(programs) == 1:
                    print(mode, {f: round(sorted(r[f] for r in next(iter(got.values())))[ROUNDS // 2], 1) for f in ("wall", "held", "peak", "cpu")})
                    continue
                row = {"case": mode, "connections": MANY, "rounds": ROUNDS, **{f: measure.summary(got, f) for f in ("wall", "held", "peak", "cpu")},
                       "bytes": size, "failed": {p: sum(r["failed"] for r in got[p]) for p in got}}
                rows.append(row)
                for f, unit in (("wall", "ms"), ("cpu", "ms"), ("held", "MB"), ("peak", "MB")):
                    r = row[f]
                    print(f"{size:<7}{mode:<5}{f:<5} rust {r['rust']:8.1f}  blood {r['blood']:8.1f} {unit}  blood/rust {r['ratio']:.2f} [{r['low']:.2f}, {r['high']:.2f}]  rust/rust {r['control']:.2f}", flush=True)
    finally:
        k("delete", "ns", "nb-forwards", "--wait=false")
    if out:
        json.dump(rows, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
