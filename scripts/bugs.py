#!/usr/bin/env python3
"""The bugs of the original that its command line shows, run in both programs (BUGS.md has them all).

    scripts/bugs.py KUBECONFIG [NUMBER...]

Works in a namespace of its own, which it deletes. Needs kubectl, target/rust/nauvi and target/nauvi. Exit code 1 when a bug
cannot be seen in the original or can be in this port."""
import base64, gzip, json, os, pty, select, signal, socket, subprocess, sys, tempfile, threading, time, uuid
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else sys.exit(__doc__)
ONLY = [int(n) for n in sys.argv[2:]]
WHO = {"Rust": f"{ROOT}/target/rust/nauvi", "Blood": os.environ.get("OURS", f"{ROOT}/target/nauvi")}
NS = f"nauvi-bugs-{uuid.uuid4().hex[:4]}"
TMP = tempfile.mkdtemp()
WORD = "hunter2-in-clear"


def kubectl(*args, stdin=None):
    r = subprocess.run(["kubectl", "--kubeconfig", KC, *args], input=stdin, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else sys.exit(f"kubectl {' '.join(args)}: {r.stderr}")


def run(path, *args, kc=KC):
    r = subprocess.run([path, "--kubeconfig", kc, *args], env={"HOME": TMP, "PATH": "/usr/bin:/bin"}, capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    return r.stdout.decode("utf8", "replace"), r.stderr.decode("utf8", "replace"), r.returncode


def kubeconfig(name, server, **more):
    """The current context of KC at another address."""
    view = json.loads(kubectl("config", "view", "--raw", "--minify", "-o", "json"))
    view["clusters"][0]["cluster"].update(server=server)
    if more.get("plain"):
        view["clusters"][0]["cluster"], view["users"][0]["user"] = {"server": server}, {}
    with open(f"{TMP}/{name}", "w") as f:
        json.dump(view, f)
    return f"{TMP}/{name}"


def serve(answer):
    """A server that gives `answer` to each connection's first request and hangs up; its port."""
    s = socket.create_server(("127.0.0.1", 0), backlog=64)

    def one(c):
        got = b""
        while b"\r\n\r\n" not in got and (more := c.recv(65536)):
            got += more
        if got:
            c.sendall(answer)
        c.close()

    def loop():
        while True:
            threading.Thread(target=one, args=(s.accept()[0],), daemon=True).start()
    threading.Thread(target=loop, daemon=True).start()
    return s.getsockname()[1]


def http(code, body):
    return f"HTTP/1.1 {code}\r\ncontent-type: application/json\r\ncontent-length: {len(body)}\r\n\r\n{body}".encode()


class Wire:
    """A way to the API server that can be cut."""

    def __init__(self):
        host, port = json.loads(kubectl("config", "view", "--minify", "-o", "json"))["clusters"][0]["cluster"]["server"].split("//")[1].rsplit(":", 1)
        self.to, self.ends, self.door = (host, int(port)), [], socket.create_server(("127.0.0.1", 0))
        threading.Thread(target=self.loop, daemon=True).start()
        self.kc = kubeconfig(f"wire-{self.door.getsockname()[1]}", f"https://127.0.0.1:{self.door.getsockname()[1]}")

    def loop(self):
        while True:
            a, b = self.door.accept()[0], socket.create_connection(self.to)
            self.ends += [a, b]
            for x, y in ((a, b), (b, a)):
                threading.Thread(target=self.pump, args=(x, y), daemon=True).start()

    def pump(self, x, y):
        try:
            while data := x.recv(65536):
                y.sendall(data)
        except OSError:
            pass

    def cut(self):
        for s in self.ends:
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


# Each answers whether the bug is there, and what was seen.

def helm_secret(path):
    out, err, _ = run(path, "helm", "get", "app", "-n", NS, "manifest")
    if WORD not in out and "Secret" not in out + err and "hidden" not in out + err:
        sys.exit(f"bug 1: not what was asked for: {out}{err}")
    return WORD in out, "the Secret's value is in the output" if WORD in out else "hidden"


def binary_output(path):
    out, _, code = run(path, "exec", "box", "-n", NS, "--", "sh", "-c", r"printf 'a\351b'")
    return out == "" and code == 0, f"{out!r}, exit code {code}"


def lost_session(path):
    wire = Wire()
    pid, fd = pty.fork()
    if pid == 0:
        os.execve(path, [path, "--kubeconfig", wire.kc, "attach", "shell", "-n", NS], {"HOME": TMP, "PATH": "/usr/bin:/bin", "TERM": "xterm"})
    said, end, cut = b"", time.time() + 10, False
    typed = time.time()
    while time.time() < end:
        if select.select([fd], [], [], 0.1)[0]:
            try:
                said += os.read(fd, 65536)
            except OSError:
                break
        # A key now and then, as from someone at the terminal: for the prompt, and to see that nobody answers.
        if time.time() - typed > 1:
            typed = time.time()
            try:
                os.write(fd, b"\r")
            except OSError:
                break
        if not cut and (b"# " in said or b"$ " in said):
            cut, said = True, b""
            wire.cut()
    else:
        os.kill(pid, signal.SIGKILL)
        os.waitpid(pid, 0)
        return True, "still waiting after 10 seconds, whatever is typed: killed"
    code = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
    if not cut:
        sys.exit(f"bug 3: the session never started: {said!r}")
    return code == 0, f"exit code {code}, {said.decode('utf8', 'replace').strip()!r}"


def odd_name(path):
    out, err, code = run(path, "yaml", f"namespace/{NS}/secrets/plain")
    said = base64.b64encode(WORD.encode()).decode()
    return said in out or WORD in out, "the Secret's value is in the output" if said in out or WORD in out else f"exit code {code}, {err.strip()}"


LOGIN = kubeconfig("login", f"http://127.0.0.1:{serve(http('401 Unauthorized', '{}'))}", plain=True)
HANGS_UP = kubeconfig("hangs-up", f"http://127.0.0.1:{serve(http('200 OK', json.dumps({'kind': 'NamespaceList', 'apiVersion': 'v1', 'metadata': {}, 'items': []})))}", plain=True)


def lost_status(path):
    _, err, _ = run(path, "namespaces", kc=LOGIN)
    return "(0)" in err, err.strip().split("): ")[-1]


def hung_up(path):
    with ThreadPoolExecutor(12) as pool:
        bad = [err for _, err, code in pool.map(lambda _: run(path, "namespaces", kc=HANGS_UP), range(150)) if code]
    return bool(bad), f"{len(bad)} of 150 failed" + (f": {bad[0].strip()}" if bad else "")


CHECKS = [(1, "a Secret in a Helm release with a repeated field", helm_secret), (2, "output that is not UTF-8", binary_output), (3, "a session whose connection is cut", lost_session),
          (27, "a Secret named as a part of a namespace", odd_name), (33, "a 401 without a code in its body", lost_status), (34, "a server that hangs up after each answer", hung_up)]


def main():
    twice = f"apiVersion: v1\nkind: Secret\nmetadata:\n  name: db\n  name: db\nstringData:\n  password: {WORD}\n"
    release = {"name": "app", "version": 1, "namespace": NS, "manifest": f"---\n{twice}", "chart": {"metadata": {"name": "app", "version": "1.0.0"}}, "info": {"status": "deployed", "first_deployed": "2026-01-01T00:00:00Z", "last_deployed": "2026-01-01T00:00:00Z"}}
    packed = base64.b64encode(base64.b64encode(gzip.compress(json.dumps(release).encode()))).decode()
    kubectl("create", "namespace", NS)
    try:
        kubectl("apply", "-n", NS, "-f", "-", stdin=json.dumps({"apiVersion": "v1", "kind": "List", "items": [
            {"apiVersion": "v1", "kind": "Secret", "type": "helm.sh/release.v1", "metadata": {"name": "sh.helm.release.v1.app.v1", "labels": {"owner": "helm", "name": "app", "status": "deployed", "version": "1"}}, "data": {"release": packed}},
            {"apiVersion": "v1", "kind": "Secret", "metadata": {"name": "plain"}, "stringData": {"password": WORD}},
            {"apiVersion": "v1", "kind": "Pod", "metadata": {"name": "box"}, "spec": {"terminationGracePeriodSeconds": 0, "containers": [{"name": "box", "image": "busybox:1.36", "command": ["sleep", "3600"]}]}},
            {"apiVersion": "v1", "kind": "Pod", "metadata": {"name": "shell"}, "spec": {"terminationGracePeriodSeconds": 0, "containers": [{"name": "shell", "image": "busybox:1.36", "command": ["sh"], "stdin": True, "tty": True}]}}]}))
        kubectl("wait", "-n", NS, "pod/box", "pod/shell", "--for=condition=Ready", "--timeout=60s")
        wrong = 0
        for number, what, check in CHECKS:
            if ONLY and number not in ONLY:
                continue
            print(f"{number}. {what}")
            for name, path in WHO.items():
                there, seen = check(path)
                wrong += there != (name == "Rust")
                print(f"   {name:5} {'BUG ' if there else 'fine'}  {seen[:200]}")
        return 1 if wrong else 0
    finally:
        kubectl("delete", "namespace", NS, "--wait=false")


sys.exit(main())
