"""Layer 4, the whole desktop app with its window, seen from outside.

    app.py RUST.app BLOOD.app DATA_DIR [OUT.json]     (ROUNDS=20, ONLY=regex)

THIS OPENS WINDOWS ON THE SCREEN, one at a time for a few seconds each: leave the machine alone while it runs.

Both apps get the same recorded cluster (bench/server.py), the same settings file (last view: Pods) and a new home of
their own, so neither reads the user's kubeconfig or settings. They run from copies under another bundle id and without
the claim on `nauvi://`.

- window: from the start of the process until its window is on the screen. Both show it once it has something to show.
- start over: until the app is at rest after the pods arrived: the rows stand and what moved on the way in is still (both
  let the counts swell for 0.6 s). The rows can be read before that. An app is at rest from the last 50 ms in which it
  used more than a fifth of a core.
- changes: 20,000 pod changes sent at once, until it is at rest again, and the CPU they took.
- memory (macOS "footprint"), idle CPU: with the table standing. WebKit's processes count for the app that started them.
"""
import ctypes, json, os, plistlib, re, shutil, subprocess, sys, tempfile, time
import data, measure
from backend import footprint, show
from server import Server

ROUNDS = int(os.environ.get("ROUNDS", 20))
BURST = 20000
STEP = 0.05
c, cf, cg = ctypes.CDLL(None), *(ctypes.CDLL(f"/System/Library/Frameworks/{n}.framework/{n}") for n in ("CoreFoundation", "CoreGraphics"))
libproc = ctypes.CDLL("/usr/lib/libproc.dylib")
P = ctypes.c_void_p
cf.CFArrayGetValueAtIndex.restype = cf.CFDictionaryGetValue.restype = cg.CGWindowListCopyWindowInfo.restype = P
cf.CFArrayGetValueAtIndex.argtypes, cf.CFDictionaryGetValue.argtypes = [P, ctypes.c_long], [P, P]
cf.CFArrayGetCount.argtypes, cf.CFRelease.argtypes, cf.CFNumberGetValue.argtypes = [P], [P], [P, ctypes.c_long, P]
cf.CFArrayGetCount.restype = ctypes.c_long


def number(entry, key):
    out = ctypes.c_double()
    n = cf.CFDictionaryGetValue(entry, P.in_dll(cg, key))
    return cf.CFNumberGetValue(n, 13, ctypes.byref(out)) and out.value if n else 0


def has_window(pid):
    """Whether a normal window of that process is on the screen."""
    all_of = P(cg.CGWindowListCopyWindowInfo(1, 0))  # on screen only
    try:
        rows = (cf.CFArrayGetValueAtIndex(all_of, i) for i in range(cf.CFArrayGetCount(all_of)))
        return any(number(r, "kCGWindowOwnerPID") == pid and number(r, "kCGWindowLayer") == 0 and number(r, "kCGWindowAlpha") > 0 for r in rows)
    finally:
        cf.CFRelease(all_of)


def family(pid):
    """The process and those macOS holds it responsible for: WebKit's are children of launchd."""
    pids = (ctypes.c_int * 8192)()
    n = libproc.proc_listallpids(pids, ctypes.sizeof(pids))
    return [p for p in pids[:n] if p == pid or p and c.responsibility_get_pid_responsible_for_pid(p) == pid]


class App:
    """A process that answers for itself, as one opened from the Finder: else macOS holds the terminal responsible for its
    WebKit helpers, and `family` misses them."""

    def __init__(self, program, env):
        attr, actions, pid = P(), P(), ctypes.c_int()
        c.posix_spawnattr_init(ctypes.byref(attr))
        if c.responsibility_spawnattrs_setdisclaim(ctypes.byref(attr), 1):
            sys.exit("cannot make the app answer for itself")
        c.posix_spawn_file_actions_init(ctypes.byref(actions))
        for fd, how in ((0, os.O_RDONLY), (1, os.O_WRONLY), (2, os.O_WRONLY)):
            c.posix_spawn_file_actions_addopen(ctypes.byref(actions), fd, b"/dev/null", how, 0)
        # Not in the repository: macOS asks the user before an app may look into Documents, and the app waits for the answer.
        c.posix_spawn_file_actions_addchdir_np(ctypes.byref(actions), env["HOME"].encode())
        texts = [f"{k}={v}".encode() for k, v in env.items()]
        bad = c.posix_spawn(ctypes.byref(pid), program.encode(), ctypes.byref(actions), ctypes.byref(attr),
                            (ctypes.c_char_p * 2)(program.encode(), None), (ctypes.c_char_p * (len(texts) + 1))(*texts, None))
        if bad:
            sys.exit(f"{program}: {os.strerror(bad)}")
        self.pid, self.gone = pid.value, False

    def poll(self):
        self.gone = self.gone or os.waitpid(self.pid, os.WNOHANG)[0] != 0
        return 0 if self.gone else None

    def stop(self):
        if self.poll() is None:
            os.kill(self.pid, 9)
            os.waitpid(self.pid, 0)
            self.gone = True


def used(pid):
    """(footprint MB, CPU ms) of the app with its helpers."""
    of = []
    for p in family(pid):
        try:
            of.append(footprint(p))
        except OSError:
            pass  # gone since it was listed
    return sum(m for m, _ in of), sum(ms for _, ms in of)


def rest(pid, quiet=0.6, most=60):
    """Watches the app until it has been at rest for `quiet` seconds: (when that began, CPU ms until then)."""
    since, cpu = time.time(), used(pid)[1]
    end, begin, begun_cpu = since + most, since, cpu
    while time.time() - begin < quiet:
        if time.time() > end:
            sys.exit("an app never came to rest")
        time.sleep(STEP)
        now, ms = time.time(), used(pid)[1]
        if ms - cpu > (now - since) * 1000 / 5:
            begin, begun_cpu = now, ms
        since, cpu = now, ms
    return begin, begun_cpu


def copy(app, name, folder):
    """The app under a bundle id of its own, so nothing of an installed nauvi is touched."""
    to = f"{folder}/{name}.app"
    shutil.copytree(app, to, symlinks=True)
    info = plistlib.load(open(f"{to}/Contents/Info.plist", "rb"))
    info["CFBundleIdentifier"] = f"com.nauvi.bench.{name}"
    info.pop("CFBundleURLTypes", None)
    plistlib.dump(info, open(f"{to}/Contents/Info.plist", "wb"))
    subprocess.run(["codesign", "--force", "--deep", "-s", "-", to], check=True, capture_output=True)
    return f"{to}/Contents/MacOS/{info['CFBundleExecutable']}"


def once(program, server, tmp):
    home = tempfile.mkdtemp(dir=tmp)
    for app in ("com.nauvi.app", "com.nauvi.blood"):
        config = f"{home}/Library/Application Support/{app}"
        os.makedirs(config)
        json.dump({"version": 1, "theme": "dark", "check_updates": False, "welcomed": True, "tips_left": 0,
                   "contexts": {"bench": {"view": "v1/pods"}}}, open(f"{config}/settings.json", "w"))
    env = {"HOME": home, "CFFIXED_USER_HOME": home, "TMPDIR": f"{home}/", "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8",
           "KUBECONFIG": server.kubeconfig(f"{home}/config")}
    server.seen[0] = server.seen[1] = 0
    start = time.time()
    p = App(program, env)
    try:
        while not has_window(p.pid):
            if time.time() - start > 30 or p.poll() is not None:
                sys.exit(f"{program}: no window")
            time.sleep(0.002)
        got = {"window": (time.time() - start) * 1000}
        while not server.seen[1]:
            if time.time() - start > 60 or p.poll() is not None:
                sys.exit(f"{program}: never asked for the pods")
            time.sleep(0.005)
        got["asked"] = (server.seen[0] - start) * 1000
        at, got["table cpu"] = rest(p.pid)
        got["table"] = (at - start) * 1000
        time.sleep(1)
        got["memory"], before = used(p.pid)
        time.sleep(3)
        got["idle cpu"] = (used(p.pid)[1] - before) / 3
        before, sent = used(p.pid)[1], time.time()
        server.go()
        time.sleep(STEP * 4)
        at, cpu = rest(p.pid)
        got["changes"], got["changes cpu"] = (at - sent) * 1000, cpu - before
        time.sleep(1)
        got["memory after"] = used(p.pid)[0]
        return got
    finally:
        p.stop()
        server.go_event.clear()


SHOWN = (("window", "window on screen", "ms"), ("asked", "pods asked for", "ms"), ("table", "start over", "ms"), ("table cpu", "CPU until then", "ms"),
         ("memory", "memory", "MB"), ("idle cpu", "idle CPU per second", "ms"), ("changes", f"{BURST} changes", "ms"),
         ("changes cpu", "CPU for them", "ms"), ("memory after", "memory after them", "MB"))


def size(app):
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(app) for f in fs if not os.path.islink(os.path.join(d, f)))


def main(rust, blood, folder, out=None):
    files, rows = data.write(folder), []
    sizes = {"rust": size(rust), "blood": size(blood)}
    print("app          " + "  ".join(f"{p} {n / 1e6:.1f} MB" for p, n in sizes.items()))
    with tempfile.TemporaryDirectory(dir="/tmp", ignore_cleanup_errors=True) as tmp:
        programs = {"rust": copy(rust, "rust", tmp), "blood": copy(blood, "blood", tmp)}
        programs["rust again"] = programs["rust"]
        for n in (1000, 10000):
            if not re.search(os.environ.get("ONLY", ""), str(n)):
                continue
            server = Server({"/api/v1/pods": open(files[f"pods-{n}.json"], "rb").read()}, burst=BURST, hold=True)
            got = measure.turns(max(ROUNDS // 2, 3) if n > 1000 else ROUNDS, list(programs), lambda p: once(programs[p], server, tmp))
            server.stop()
            row = {"case": f"app {n}", "burst": BURST, "rounds": len(got["rust"]), **{f: measure.summary(got, f) for f, _, _ in SHOWN}}
            rows.append(row)
            for f, label, unit in SHOWN:
                show(f"{n} pods: {label}", row[f], unit)
    if out:
        json.dump({"size": sizes, "rows": rows}, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
