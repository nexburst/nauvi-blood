"""The runner behind parity.sh."""
import base64, calendar, difflib, fcntl, http.server, json, os, pty, re, secrets, select, shlex, shutil, signal
import struct, subprocess, sys, tempfile, termios, threading, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
KIND = f"{ROOT}/.100x/kind.kubeconfig"
BIN = {"rust": f"{ROOT}/target/rust/nauvi", "ours": os.path.abspath(os.environ.get("OURS", "target/nauvi"))}
NODE = "nauvi-blood-control-plane"
RUN = secrets.token_hex(2)
# One namespace for reads, and one per binary for writes: names of one length, so tables align.
NS = {"rust": f"parity-r-{RUN}", "ours": f"parity-o-{RUN}", "read": f"parity-s-{RUN}"}
os.makedirs(f"{ROOT}/.100x/tmp-cli", exist_ok=True)
TMP = tempfile.mkdtemp(prefix="parity-", dir=f"{ROOT}/.100x/tmp-cli")
FILES = f"{ROOT}/scripts/parity.d"

# Started with `&`, a script ignores Ctrl-C, and so would the binaries it starts.
signal.signal(signal.SIGINT, signal.default_int_handler)

plant = "--plant" in sys.argv
only = [a for a in sys.argv[1:] if a != "--plant"]


def kubectl(*args, **kw):
    return subprocess.run(["kubectl", "--kubeconfig", KIND, *args], capture_output=True, text=True, **kw)


def must(r):
    if r.returncode:
        sys.exit(f"setup failed: {' '.join(map(str, r.args))}\n{r.stdout}{r.stderr}")
    return r.stdout


# --- What the kind cluster does not have: a small API server ---------------------------------

def report(ns, kind, name, container, tag, vulns, registry="index.docker.io", repo="library/nginx"):
    count = lambda s: sum(v[3] == s for v in vulns)
    return {"apiVersion": "aquasecurity.github.io/v1alpha1", "kind": "VulnerabilityReport",
            "metadata": {"name": f"{kind.lower()}-{name}-{container}", "namespace": ns, "uid": f"u-{name}-{container}", "creationTimestamp": "2026-01-02T03:04:05Z",
                         "labels": {"trivy-operator.resource.kind": kind, "trivy-operator.resource.name": name, "trivy-operator.resource.namespace": ns, "trivy-operator.container.name": container}},
            "report": {"artifact": {"repository": repo, "tag": tag, "digest": "sha256:" + "ab12" * 16}, "registry": {"server": registry},
                       "scanner": {"name": "Trivy", "vendor": "Aqua Security", "version": "0.69.3"}, "updateTimestamp": "2026-01-03T03:04:05Z",
                       "summary": {"criticalCount": count("CRITICAL"), "highCount": count("HIGH"), "mediumCount": count("MEDIUM"), "lowCount": count("LOW"), "unknownCount": count("UNKNOWN"), "noneCount": 0},
                       "vulnerabilities": [{"vulnerabilityID": i, "resource": p, "installedVersion": a, "severity": s, "fixedVersion": f, "title": f"{p}: \"quoted\" <b> ñ", "score": 7.5, "primaryLink": f"https://avd.aquasec.com/nvd/{i.lower()}", "links": [], "target": ""} for i, p, a, s, f in vulns]}}


REPORTS = [
    report("shop", "ReplicaSet", "web-5f6b7c", "nginx", "1.27", [("CVE-2026-1", "openssl", "3.0.11", "CRITICAL", "3.0.15"), ("CVE-2026-2", "openssl", "3.0.11", "HIGH", "3.0.14, 3.1.6"), ("CVE-2026-3", "curl", "7.88", "HIGH", ""), ("CVE-2026-4", "zlib", "1.2", "LOW", "1.3"), ("CVE-2026-5", "perl", "5.36", "UNKNOWN", "")]),
    report("shop", "StatefulSet", "cache", "redis", "7", [("CVE-2026-9", "libc6", "2.36", "MEDIUM", "2.37")], repo="library/redis"),
    report("lab", "Pod", "clean", "app", "v1", [], registry="ghcr.io", repo="org/app"),
]


def listed(kind, items):
    return {"kind": kind, "apiVersion": "v1", "metadata": {"resourceVersion": "1"}, "items": items}


def pod(ns, name, container, image, owner):
    return {"metadata": {"name": name, "namespace": ns, "uid": f"p-{name}", "creationTimestamp": "2026-01-02T03:04:05Z", "ownerReferences": [{"apiVersion": "apps/v1", "kind": owner[0], "name": owner[1], "uid": "o", "controller": True}] if owner else []},
            "spec": {"containers": [{"name": container, "image": image}]}, "status": {"phase": "Running", "containerStatuses": [{"name": container, "image": image, "imageID": "docker.io/library/x@sha256:" + "ab12" * 16, "ready": True, "restartCount": 0, "state": {"running": {}}}]}}


FAKE_PODS = [pod("shop", "web-5f6b7c-aaaaa", "nginx", "nginx:1.27", ("ReplicaSet", "web-5f6b7c")), pod("shop", "cache-0", "redis", "redis:7", ("StatefulSet", "cache")), pod("lab", "clean", "app", "ghcr.io/org/app:v1", None), pod("lab", "unscanned", "x", "busybox", None)]


def status(code, reason, message):
    return code, {"kind": "Status", "apiVersion": "v1", "metadata": {}, "status": "Failure", "message": message, "reason": reason, "code": code}


def odd(items='[{"metadata": {"name": "a", "creationTimestamp": "2026-01-02T03:04:05Z"}}]'):
    return '{"kind": "List", "metadata": {}, "items": %s}' % items


# What a proxy or a broken server may say in place of a list: `@kc=odd-NAME`.
ODD = {"gateway": '{"message":"login required","code":"SSO_EXPIRED"}', "lines": '{\n  "a": 1\n}\n', "null": "null", "text": '"x"', "array": "[]", "items-map": odd("{}"), "items-null": odd("null"), "items-text": odd('"x"'),
       "items-twice": '{"items": [], "metadata": {}, "items": []}', "entry-null": odd("[null]"), "entry-text": odd('["x"]'), "entry-bare": odd("[{}]"), "utf8": odd('[{"metadata": {"name": "a\udcff"}}]'),
       "surrogate": odd('[{"metadata": {"name": "a\\ud800b"}}]'), "name-map": odd('[{"metadata": {"name": {"a": 1}}}]'), "name-number": odd('[{"metadata": {"name": 7}}]'), "name-null": odd('[{"metadata": {"name": null}}]'),
       "meta-twice": odd('[{"metadata": {"name": "a"}, "metadata": {"name": "b"}}]'), "meta-null": odd('[{"metadata": null}]'), "meta-text": odd('[{"metadata": "x"}]'), "time-word": odd('[{"metadata": {"name": "a", "creationTimestamp": "yesterday"}}]'),
       "time-number": odd('[{"metadata": {"name": "a", "creationTimestamp": 5}}]'), "labels-list": odd('[{"metadata": {"name": "a", "labels": []}}]'), "label-number": odd('[{"metadata": {"name": "a", "labels": {"x": 1}}}]'),
       "good": odd()}


class Fake(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def answer(self):
        self.rfile.read(int(self.headers.get("content-length") or 0))
        mode, _, path = self.path.split("?")[0].lstrip("/").partition("/")
        code, body = 200, None
        if mode == "html":
            code, body = 403, "<html><body>Forbidden by the proxy</body></html>"
        elif mode == "garbage":
            body = "{not json"
        elif mode == "err500":
            code, body = status(500, "InternalError", "etcd is on fire")
        elif mode == "unauth":
            code, body = status(401, "Unauthorized", "Unauthorized")
        elif mode == "blank":
            code, body = 502, ""
        elif mode.startswith("odd-") and re.fullmatch(r"(api/v1|apis/[^/]+/[^/]+)/(namespaces/[^/]+/)?[a-z]+", path):
            body = ODD[mode[4:]]
        elif path == "apis/broken.io/v1":
            code, body = 503, "service unavailable\n"
        elif mode == "broken" and "watch=" in self.path:
            code, body = status(500, "InternalError", "no watching here")
        elif path == "version":
            body = {"major": "1", "minor": "37", "gitVersion": "v1.37.0"}
        elif path == "api":
            body = {"kind": "APIVersions", "versions": ["v1"], "serverAddressByClientCIDRs": []}
        elif path == "api/v1":
            body = {"kind": "APIResourceList", "groupVersion": "v1", "resources": [{"name": "pods", "singularName": "pod", "namespaced": True, "kind": "Pod", "shortNames": ["po"], "verbs": ["get", "list", "watch"]}, {"name": "namespaces", "singularName": "namespace", "namespaced": False, "kind": "Namespace", "shortNames": ["ns"], "verbs": ["get", "list", "watch"]}]}
        elif path == "apis":
            b = {"groupVersion": "broken.io/v1", "version": "v1"}
            g = {"groupVersion": "aquasecurity.github.io/v1alpha1", "version": "v1alpha1"}
            body = {"kind": "APIGroupList", "apiVersion": "v1", "groups": [{"name": "aquasecurity.github.io", "versions": [g], "preferredVersion": g}] if mode == "trivy" else [{"name": "broken.io", "versions": [b], "preferredVersion": b}] if mode == "broken" else []}
        elif path == "apis/aquasecurity.github.io/v1alpha1" and mode == "trivy":
            body = {"kind": "APIResourceList", "groupVersion": "aquasecurity.github.io/v1alpha1", "resources": [{"name": "vulnerabilityreports", "singularName": "vulnerabilityreport", "namespaced": True, "kind": "VulnerabilityReport", "shortNames": ["vuln"], "verbs": ["get", "list", "watch"]}]}
        elif m := re.fullmatch(r"apis/aquasecurity.github.io/v1alpha1/(?:namespaces/([^/]+)/)?vulnerabilityreports", path):
            body = {**listed("VulnerabilityReportList", [r for r in REPORTS if m[1] in (None, r["metadata"]["namespace"])]), "apiVersion": "aquasecurity.github.io/v1alpha1"} if mode == "trivy" else None
        elif (m := re.fullmatch(r"apis/aquasecurity.github.io/v1alpha1/namespaces/([^/]+)/vulnerabilityreports/([^/]+)", path)) and mode == "trivy":
            body = next((r for r in REPORTS if (m[1], m[2]) == (r["metadata"]["namespace"], r["metadata"]["name"])), None)
        elif m := re.fullmatch(r"api/v1/(?:namespaces/([^/]+)/)?pods", path):
            body = listed("PodList", [p for p in FAKE_PODS if m[1] in (None, p["metadata"]["namespace"])])
        elif path == "api/v1/namespaces":
            body = listed("NamespaceList", [{"metadata": {"name": n, "creationTimestamp": "2026-01-02T03:04:05Z"}, "status": {"phase": "Active"}} for n in ("lab", "shop")])
        if body is None:
            code, body = 404, "404 page not found\n"
        data = (body if isinstance(body, str) else json.dumps(body)).encode("utf-8", "surrogateescape")
        self.send_response(code)
        self.send_header("content-type", "application/json" if not isinstance(body, str) else "text/plain")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PATCH = do_PUT = do_DELETE = answer

    def log_message(self, *a):
        pass


# --- Setting up ------------------------------------------------------------------------------

def kubeconfigs():
    """The files `@kc=NAME` names, in $DIR."""
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fake)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    kind = json.loads(must(kubectl("config", "view", "--raw", "--minify", "-o", "json")))
    cluster, user, ctx = kind["clusters"][0], kind["users"][0], kind["contexts"][0]["name"]

    def write(name, cluster=cluster["cluster"], user=user["user"], ns=None, current=ctx, extra=()):
        c = {"cluster": "c", "user": "u", **({"namespace": ns} if ns else {})}
        kc = {"apiVersion": "v1", "kind": "Config", "current-context": current, "clusters": [{"name": "c", "cluster": cluster}],
              "users": [{"name": "u", "user": user}], "contexts": [{"name": ctx, "context": c}, *extra]}
        with open(f"{TMP}/{name}", "w") as f:
            json.dump({k: v for k, v in kc.items() if v is not None}, f)

    write("kind")
    write("ctxns", ns=NS["read"])
    write("two", current="other", extra=[{"name": "other", "context": {"cluster": "c", "user": "u", "namespace": "demo"}}])
    write("nocurrent", current=None)
    write("badcurrent", current="gone")
    write("nouser", extra=[{"name": "x", "context": {"cluster": "c", "user": "nobody"}}], current="x")
    write("nocluster", extra=[{"name": "x", "context": {"cluster": "nowhere", "user": "u"}}], current="x")
    write("dead", cluster={"server": "https://127.0.0.1:1"})
    write("nohost", cluster={"server": "https://no-such-host.invalid:6443"})
    write("badurl", cluster={"server": "not a url"})
    write("noca", cluster={"server": cluster["cluster"]["server"]})
    write("insecure", cluster={"server": cluster["cluster"]["server"], "insecure-skip-tls-verify": True})
    write("badca", cluster={**cluster["cluster"], "certificate-authority-data": base64.b64encode(b"nonsense").decode()})
    write("cafile", cluster={"server": cluster["cluster"]["server"], "certificate-authority": "/nonexistent/ca.crt"})
    write("badtoken", user={"token": "wrong"})
    write("anonymous", user={})
    write("tokenfile", user={"tokenFile": "/nonexistent/token"})
    plugin = lambda *a, **k: {"exec": {"apiVersion": "client.authentication.k8s.io/v1", "command": "sh", "args": ["-c", *a], "interactiveMode": "Never", **k}}
    write("plugin-gone", user={"exec": {"apiVersion": "client.authentication.k8s.io/v1", "command": "no-such-plugin", "interactiveMode": "Never", "installHint": "Install it with brew."}})
    write("plugin-fails", user=plugin("echo you must log in >&2; exit 7"))
    write("plugin-junk", user=plugin("echo hello"))
    write("plugin-slow", user=plugin("sleep 30"))
    write("plugin-asks", user=plugin("echo", interactiveMode="Always"))
    for mode in ("html", "garbage", "err500", "unauth", "blank", "trivy", "bare", "broken", *(f"odd-{n}" for n in ODD)):
        write(mode, cluster={"server": f"http://127.0.0.1:{server.server_port}/{mode}"}, user={})
    for name, text in {"empty": "", "garbage-file": "a: [b\n: c", "list-file": "- a\n- b\n", "binary-file": "\x00\x01"}.items():
        open(f"{TMP}/{name}", "w").write(text)
    os.mkdir(f"{TMP}/folder")
    return write


MANIFESTS = {
    "cm.yaml": "apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: applied\ndata:\n  a: b\n",
    "cm2.yaml": "apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: applied\ndata:\n  a: c\n",
    "many.yaml": "# first\n---\napiVersion: v1\nkind: ConfigMap\nmetadata: {name: many-1}\n---\n\n---\napiVersion: v1\nkind: Secret\nmetadata: {name: many-2}\nstringData: {k: v}\n---\napiVersion: apps/v1\nkind: Deployment\nmetadata: {name: many-3}\nspec: {replicas: 0, selector: {matchLabels: {a: b}}, template: {metadata: {labels: {a: b}}, spec: {containers: [{name: c, image: 'busybox:1.36'}]}}}\n",
    "half.yaml": "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: half-1}\n---\napiVersion: v1\nkind: ConfigMap\nmetadata: {name: Bad_Name}\n---\napiVersion: v1\nkind: ConfigMap\nmetadata: {name: half-3}\n",
    "list.yaml": "apiVersion: v1\nkind: List\nitems:\n- apiVersion: v1\n  kind: ConfigMap\n  metadata: {name: in-list}\n",
    "json.json": '{"apiVersion":"v1","kind":"ConfigMap","metadata":{"name":"from-json"},"data":{"x":"1"}}',
    "nokind.yaml": "apiVersion: v1\nmetadata: {name: x}\n", "noname.yaml": "apiVersion: v1\nkind: ConfigMap\ndata: {a: b}\n",
    "badkind.yaml": "apiVersion: example.com/v1\nkind: Widget\nmetadata: {name: x}\n", "bad.yaml": "a: [b\n: c", "none.yaml": "\n---\n# nothing\n",
    "scalar.yaml": "just text\n", "badfield.yaml": "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: x}\ndata: {a: {b: 1}}\n",
    "ns.yaml": "apiVersion: v1\nkind: Namespace\nmetadata: {name: default}\n",
}


# What `nauvi show` starts: the app's program, as `app --ask-ai-show FILE REQUEST`.
APPS = {"opens": 'cat "$2" >&2; echo opened > "$2"', "drops": 'printf "dropped\nThe view is not allowed.\n" > "$2"', "reads": 'read x && exit 1; echo opened > "$2"',
        "checks": '[ "$1" = --ask-ai-show ] && [ "$(cat "$2")" = tok ] && [ "$(stat -f %Lp "$2")" = 600 ] && printf "dropped\n%s\n" "$3" > "$2"', "late": '(sleep 1; echo opened > "$2") &'}


def setup():
    write = kubeconfigs()
    for name, text in APPS.items():
        with open(f"{TMP}/app-{name}", "w", opener=lambda p, f: os.open(p, f, 0o755)) as f:
            f.write(f"#!/bin/sh\n{text}\n")
    for name, text in MANIFESTS.items():
        open(f"{TMP}/{name}", "w").write(text)

    def namespace(ns):
        must(kubectl("create", "namespace", ns))
        must(kubectl("apply", "-n", ns, "-f", "-", input=open(f"{FILES}/objects.yaml").read().replace("$NS", ns)))
        helm = ["helm", "--kubeconfig", KIND, "-n", ns]
        env = {**os.environ, "HOME": TMP}
        must(subprocess.run([*helm, "install", "demo", f"{FILES}/chart"], capture_output=True, text=True, env=env))
        must(subprocess.run([*helm, "upgrade", "demo", f"{FILES}/chart", "--set", "greeting=hi there"], capture_output=True, text=True, env=env))
        waits = [("deploy/web", "Available"), ("job/once", "Complete"), ("job/fails", "Failed"), ("pod/duo", "Ready"), ("pod/echo", "Ready"), ("pod/shell", "Ready"),
                 ("pod/doomed", "Ready"), ("pod/on-node", "Ready"), ("pod/db-0", "Ready"), ("deploy/demo-app", "Available")]
        for what, cond in waits:
            must(kubectl("wait", "-n", ns, what, f"--for=condition={cond}", "--timeout=60s"))

    # Left by a run that was killed: only this script's, only when nobody can still be using them.
    old = [n["metadata"]["name"] for n in json.loads(must(kubectl("get", "namespaces", "-o", "json")))["items"] if re.fullmatch(r"parity-[ors]-[0-9a-f]{4}", n["metadata"]["name"])
           and time.time() - calendar.timegm(time.strptime(n["metadata"]["creationTimestamp"], "%Y-%m-%dT%H:%M:%SZ")) > 3600]
    if old:
        kubectl("delete", "namespace", "--wait=false", "--ignore-not-found", *old)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(namespace, NS.values()))
    token = must(kubectl("create", "token", "limited", "-n", NS["read"], "--duration=1h")).strip()
    write("limited", user={"token": token}, ns=NS["read"])


# --- Running ---------------------------------------------------------------------------------

class Case:
    def __init__(self, n, line):
        self.n, self.line, self.opts, self.args = n, line, {"env": []}, []
        words = shlex.split(line)
        while words and words[0].startswith("@"):
            key, _, value = words.pop(0)[1:].partition("=")
            self.opts["env"].append(value) if key == "env" else self.opts.__setitem__(key, value)
        self.args = words


def run(case, who):
    o, ns = case.opts, NS[who] if "seq" in case.opts else NS["read"]
    kc = o.get("kc", "kind")
    kc = kc if kc.startswith("/") else f"{TMP}/{kc}"

    def fill(s):
        return s.replace("$NS", ns).replace("$DIR", TMP).replace("$NODE", NODE).replace("$KC", f"{TMP}/kind")

    home = tempfile.mkdtemp(dir=TMP)
    env = {"HOME": home, "PATH": os.environ["PATH"], "TERM": "xterm-256color", "LANG": "en_US.UTF-8", "KUBECONFIG": "/nonexistent"}
    env.update(fill(e).partition("=")[::2] for e in o["env"])
    argv = [BIN[who], *([] if "plain" in o else ["--kubeconfig", kc]), *map(fill, case.args)]
    limit = float(o.get("for", 30))
    if "mcp" in o:
        code, out, err = over_mcp(argv, env, home, fill(o["mcp"]), limit)
    elif "tty" in o or "type" in o:
        code, out, err = on_terminal(argv, env, fill(o.get("type", "")).encode().decode("unicode_escape").encode(), limit)
    else:
        p = subprocess.Popen(argv, env=env, cwd=home, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if "lines" in o:  # the reader goes away: `nauvi … | head -N`
            p.stdin.close()
            out = b"".join(p.stdout.readline() for _ in range(int(o["lines"])))
            if "for" in o:  # not while the first answer is still being written: which of the two is faster would decide
                time.sleep(0.5)
            p.stdout.close()
            p.stdin = p.stdout = None
            data = None
        else:
            out, data = b"", fill(o.get("stdin", "")).encode().decode("unicode_escape").encode("latin-1")
        if "hold" in o:  # what is typed, and then nothing: stdin stays open until the program ends
            p.stdin.write(data)
            p.stdin.flush()
            keep, p.stdin, data = p.stdin, None, None
        try:
            more, err = p.communicate(data, limit)
        except subprocess.TimeoutExpired:
            p.send_signal(signal.SIGINT) if "for" in o else p.kill()
            try:
                more, err = p.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                p.kill()
                more, err = p.communicate()
            if "for" not in o:
                err += b"\n(parity: killed, it did not end)\n"
        out += more or b""
        code = p.returncode
    text = lambda b: b.decode("utf-8", "backslashreplace")
    got = [text(out), text(err), str(code)]
    if "after" in o:
        r = kubectl(*shlex.split(fill(o["after"])))
        got.append(r.stdout + r.stderr)
    return [s.replace(ns, "$NS").replace(home, "$HOME").replace(TMP, "$DIR").replace(BIN[who], "$BIN") for s in got]


INIT = {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "parity", "version": "1"}}


def over_mcp(argv, env, home, calls, limit):
    """One session: each of `calls` (`TOOL {ARGS}` or a raw JSON line, `;;` between them) waits for the answer before."""
    p = subprocess.Popen(argv, env=env, cwd=home, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    timer = threading.Timer(limit, p.kill)
    timer.start()
    out = []

    def send(line, answered=True):
        p.stdin.write(line.encode() + b"\n")
        p.stdin.flush()
        if answered:
            out.append(p.stdout.readline())

    try:
        send(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": INIT}))
        send(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}), False)
        for i, call in enumerate(calls.split(";;")):
            call = call.strip()
            tool, _, args = call.partition(" ")
            if not call.startswith("{"):
                call = json.dumps({"jsonrpc": "2.0", "id": i + 2, "method": "tools/call", "params": {"name": tool, "arguments": json.loads(args or "{}")}})
            send(call)
    except BrokenPipeError:
        pass
    rest, err = p.communicate()
    timer.cancel()
    # The text of an answer by its lines.
    text = lambda b: b.replace(b"\\n", b"\n")
    return p.returncode, text(b"".join(out[1:]) + rest), err


def on_terminal(argv, env, keys, limit):
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(env["HOME"])
        os.execve(argv[0], argv, env)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
    out, start, quiet, keys = b"", time.time(), time.time(), [k for k in keys.split(b"~") if k]  # `~`: wait again
    killed = False
    while True:
        if select.select([fd], [], [], 0.1)[0]:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            if not chunk:
                break
            out, quiet = out + chunk, time.time()
        elif keys and out and time.time() - quiet > 0.7 and (keys[0][:1] != b"%" or re.search(rb"# (\x1b\[\w+)*$", out)):
            os.write(fd, keys.pop(0).lstrip(b"%"))
            quiet = time.time()
        if time.time() - start > limit and not killed:
            os.kill(pid, signal.SIGINT)
            killed = True
        if time.time() - start > limit + 10:
            os.kill(pid, signal.SIGKILL)
            break
    code = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
    os.close(fd)
    return code, out, b""


HASH = "[bcdfghjklmnpqrstvwxz2456789]"
MASKS = [(re.compile(p), r) for p, r in [
    (r'(^nauvi |"name":"nauvi","version":")\d+\.\d+\.\d+', r"\1VERSION"),  # each has its own
    (r"(\n|\x1b\[\?2004h)([^\r\n]*# )\r\x1b\[K\r\2", r"\1\2"),  # bash draws its prompt again when the window size arrives late
    (r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d(\.\d+)?( ?(Z|UTC|[+-]\d\d:?\d\d))?", "TIME"),
    (r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "UID"),
    (r"((?:resourceVersion|resource_version)\"?: ?['\"]?)\d+", r"\1N"),
    (r"\b10\.(\d+)\.\d+\.\d+\b", r"10.\1.X.X"),
    (r"\b[0-9a-f]{64}\b", "ID"), (r"\"fetched_at\": \d+", "FETCHED"),
    (r"(debug container|node shell pod): (PodInitializing|ContainerCreating)\r?\n", ""),  # seen or not, by when the pod is read
    (rf"(-(?:{HASH}{{8,10}}|[0-9a-f]{{8,10}}))-{HASH}{{5}}\b", r"\1-POD"),
    (rf"\b(once|fails|agent|nightly-manual-[a-z0-9]+|kube-api-access)-{HASH}{{5}}\b", r"\1-POD"),
    (r"\b(manual|debugger|node-shell[a-z0-9-]*|shell)-[a-z0-9]{4,12}\b", r"\1-ID"),
    (r"\b(127\.0\.0\.1|localhost|\[::1\]):\d{5}\b", r"\1:PORT"),
    (r"created: \d+", "created: N"),
    (r"(?<!\[)\b\d+(ms|s|m|h|d)(\d+(s|m|h))?\b", "AGE"),
    (r" *\bAGE\b *", " AGE "), (r"  +", "  "), (r"--+", "--"),
]]


def masked(texts):
    out = []
    for s in texts:
        for pattern, to in MASKS:
            s = pattern.sub(to, s)
        out.append(s)
    return out


def compare(case, both):
    r, o = both
    if case.planted and o:
        k = next(i for i, s in enumerate(o) if s)
        o[k] = chr(ord(o[k][0]) ^ 1) + o[k][1:]
    if r == o:
        return None
    r, o = masked(r), masked(o)
    if "sorted" in case.opts:  # lines that come from several connections at once
        r, o = [["\n".join(sorted(s.split("\n"))) for s in x] for x in (r, o)]
    if r == o:
        return None
    names = ["stdout", "stderr", "exit code", "cluster afterwards"]
    lines = []
    for name, a, b in zip(names, r, o):
        if a != b:
            lines += [f"  {name}:"] + ["    " + repr(l)[1:-1] for l in list(difflib.unified_diff(a.split("\n"), b.split("\n"), "rust", "ours", lineterm="", n=0))[2:14]]
    return "\n".join(lines)


def check(case):
    start = time.time()
    # What a read shows can change between the two runs (a restart, a new age): it gets two more
    # tries. A write does not.
    for attempt in range(1 if "seq" in case.opts else 3):
        case.tries = attempt + 1
        with ThreadPoolExecutor(2) as pool:
            both = list(pool.map(lambda who: run(case, who), ("rust", "ours")))
        if "SHOW" in os.environ:
            print(f"--- {case.line}\n" + "\n".join(both[1]))
        case.diff = compare(case, both)
        if not case.diff or "bug" in case.opts:
            break
        case.first = case.diff
        time.sleep(attempt)
    case.took = time.time() - start


def check_node(cases):
    """Cases on the shared node: all of them with one binary, then with the other."""
    got = {}
    for who in ("rust", "ours"):
        got[who] = [run(c, who) for c in cases]
        kubectl("uncordon", NODE)
    for i, c in enumerate(cases):
        c.took, c.tries, c.diff = 0, 1, compare(c, [got["rust"][i], got["ours"][i]])


def main():
    lines = [(i + 1, l.strip()) for i, l in enumerate(open("scripts/parity.cases"))]
    cases = [Case(n, l) for n, l in lines if l and not l.startswith("#") and (not only or re.search(only[0], l))]
    if not cases:
        sys.exit("no such case")
    for c in cases:
        c.planted = plant and c is cases[0]
    started = time.time()
    setup()
    ready = time.time()
    chains = {}
    for c in cases:
        chains.setdefault(c.opts.get("seq") or f"#{c.n}", []).append(c)
    node = chains.pop("node", [])
    with ThreadPoolExecutor(int(os.environ.get("JOBS", 16))) as pool:
        # What lists every namespace goes before anything changes: the two would see different moments.
        list(pool.map(check, [c for (c, *_) in [chains.pop(k) for k in [k for k, v in chains.items() if k[0] == "#" and " -A" in v[0].line]]]))
        # The chains first: they take longest.
        list(pool.map(lambda chain: [check(c) for c in chain], sorted(chains.values(), key=len, reverse=True)))
    if node:
        check_node(node)
    # A bug of the original fixed here: the outputs must differ, or the entry in BUGS.md is out of date.
    if os.path.samefile(BIN["rust"], BIN["ours"]):  # the original against itself
        for c in cases:
            c.opts.pop("bug", None)
    fixed = [c for c in cases if "bug" in c.opts and c.diff]
    for c in cases:
        if "bug" in c.opts:
            c.diff = None if c.diff else f"  the same as the original, but BUGS.md says number {c.opts['bug']} is fixed"
    bad = [c for c in cases if c.diff]
    for c in bad:
        print(f"DIFFERENT (line {c.n}): {c.line}\n{c.diff}")
    again = [c for c in cases if c.tries > 1 and not c.diff]
    if again:
        print(f"same only on a second try: {', '.join(str(c.n) for c in again)}")
        if "TIMES" in os.environ:
            for c in again:
                print(f"line {c.n}: {c.line}\n{c.first}")
    if "TIMES" in os.environ:
        for c in sorted(cases, key=lambda c: -c.took)[:12]:
            print(f"{c.took:5.1f}s {c.line}")
        print(f"setup {ready - started:.0f}s, cases {time.time() - ready:.0f}s")
    if fixed:
        print("differ on purpose, see BUGS.md: " + ", ".join(f"line {c.n} (bug {c.opts['bug']})" for c in fixed))
    print(f"{len(cases)} cases, {len(bad)} differences")
    return 1 if bad else 0


code = 2
try:
    code = main()
finally:
    kubectl("uncordon", NODE)
    if not os.environ.get("KEEP"):
        kubectl("delete", "namespace", "--wait=false", "--ignore-not-found", *NS.values())
        shutil.rmtree(TMP, ignore_errors=True)
sys.exit(code)
