"""A Kubernetes API server made of recorded answers (data/api.json) and a pod list of any size, so
the command line and the app can be measured without a cluster. Bodies over 128 KB go out in gzip
to a client that takes it, as the real one does.

    server.py --record PORT_OF_KUBECTL_PROXY    makes data/api.json (kubectl proxy of the kind cluster)
    Server({"/api/v1/pods": bytes}, burst=N)    starts it in its own process; .url, .stop()

Lists of pods come in pages (`limit`, `continue`). A watch of pods gets N changes at once, one more
pod named `zz-last`, and then stays open; with `hold` it gets them when .go() is called. Other watches
stay open and say nothing. .seen says when (time.time()) the pods were asked for and sent.
"""
import gzip, json, multiprocessing, os, socket, sys, threading, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = f"{HERE}/data/api.json"


def answer(status, body, packed):
    head = f"HTTP/1.1 {status}\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\n"
    return (head + ("Content-Encoding: gzip\r\n" if packed else "") + "\r\n").encode() + body


def change(kind, pod, version):
    pod["metadata"]["resourceVersion"] = str(version)
    return (json.dumps({"type": kind, "object": pod}, separators=(",", ":")) + "\n").encode()


def changes(pods, n):
    """N changes of the pods in turn, each with one restart more, then the pod that ends them."""
    out = []
    for i in range(n):
        pod = pods[i % len(pods)]
        for c in pod["status"].get("containerStatuses", []):
            c["restartCount"] += 1
        out.append(change("MODIFIED", pod, 1000000 + i))
    last = json.loads(json.dumps(pods[0]))
    last["metadata"]["name"] = "zz-last"
    out.append(change("ADDED", last, 1000000 + n))
    # Chunks of about 64 KB, as a busy server writes them.
    chunks, size = [[]], 0
    for line in out:
        chunks[-1].append(line)
        size += len(line)
        if size > 65536:
            chunks.append([])
            size = 0
    return b"".join(b"%x\r\n%s\r\n" % (len(c), c) for c in map(b"".join, chunks) if c)


def pages(body):
    """A function of (offset, limit) that gives the answer for that part of the list, made once."""
    whole, made = json.loads(body), {}

    def page(at, limit):
        if (at, limit) not in made:
            end = at + limit if limit else len(whole["items"])
            meta = {**whole["metadata"], "resourceVersion": "999999"}
            if end < len(whole["items"]):
                meta["continue"] = str(end)
            part = json.dumps({**whole, "metadata": meta, "items": whole["items"][at:end]}, separators=(",", ":")).encode()
            made[at, limit] = both(part)
        return made[at, limit]
    return page


def both(body):
    plain = answer("200 OK", body, False)
    return plain, answer("200 OK", gzip.compress(body, 1), True) if len(body) > 128 * 1024 else plain


def serve(listener, bodies, burst, go, seen):
    listed = bodies.get("/api/v1/pods")
    page = pages(listed) if listed else None
    if page:  # made before anyone is measured
        count = len(json.loads(listed)["items"])
        page(0, 0)
        for at in range(0, count, 500):
            page(at, 500)
    told = changes(json.loads(listed)["items"], burst) if burst else b""
    ready = {}
    for path, body in bodies.items():
        body = body if isinstance(body, bytes) else body.encode()
        ready[path] = both(body)
    missing = answer("404 Not Found", b'{"kind":"Status","apiVersion":"v1","status":"Failure","reason":"NotFound","message":"not recorded","code":404}', False)

    none = answer("200 OK", b'{"kind":"PodList","apiVersion":"v1","metadata":{"resourceVersion":"999999"},"items":[]}', False)

    def client(c):
        c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        buf = b""
        while True:
            while b"\r\n\r\n" not in buf:
                more = c.recv(65536)
                if not more:
                    return c.close()
                buf += more
            head, _, buf = buf.partition(b"\r\n\r\n")
            path, _, query = head.split(b" ", 2)[1].decode().partition("?")
            query = dict(urllib.parse.parse_qsl(query))
            pair = ready.get(path)
            pods = path == "/api/v1/pods" and page
            if "watch" in query and pair:
                c.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\n\r\n")
                if pods:
                    if go:
                        go.wait()
                    c.sendall(told)
                c.recv(1)  # until the client leaves
                return c.close()
            if pods and "labelSelector" in query:  # no recorded pod has a label the apps ask for
                c.sendall(none)
                continue
            if pods:
                seen[0] = seen[0] or time.time()
                pair = page(int(query.get("continue", 0)), int(query.get("limit", 0)))
            try:
                c.sendall(missing if pair is None else pair[b"gzip" in head.lower()])
                if pods and not seen[1] and int(query.get("limit", 0)) + int(query.get("continue", 0)) >= count:
                    seen[1] = time.time()
            except OSError:
                return c.close()

    while True:
        threading.Thread(target=client, args=(listener.accept()[0],), daemon=True).start()


class Server:
    def __init__(self, extra, burst=0, hold=False):
        listener = socket.create_server(("127.0.0.1", 0), backlog=256)
        self.url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        bodies = {**json.load(open(API)), **extra}
        fork = multiprocessing.get_context("fork")
        self.go_event, self.seen = fork.Event() if hold else None, fork.Array("d", 2)
        self.process = fork.Process(target=serve, args=(listener, bodies, burst, self.go_event, self.seen), daemon=True)
        self.process.start()
        listener.close()
        urllib.request.urlopen(f"{self.url}/version").read()  # it answers once everything is made

    def kubeconfig(self, path):
        open(path, "w").write(f'''apiVersion: v1
kind: Config
current-context: bench
clusters: [{{name: bench, cluster: {{server: "{self.url}"}}}}]
users: [{{name: bench, user: {{}}}}]
contexts: [{{name: bench, context: {{cluster: bench, user: bench, namespace: default}}}}]
''')
        return path

    def go(self):
        self.go_event.set()

    def stop(self):
        self.process.kill()


def record(port):
    def get(path):
        return urllib.request.urlopen(f"http://127.0.0.1:{port}{path}").read().decode()
    paths = ["/version", "/api", "/apis", "/api/v1", "/apis/apiextensions.k8s.io/v1/customresourcedefinitions"]
    for g in json.loads(get("/apis"))["groups"]:
        paths += [f"/apis/{v['groupVersion']}" for v in g["versions"]]
    # The lists the desktop app opens with.
    paths += ["/api/v1/nodes", "/api/v1/namespaces", "/api/v1/services", "/api/v1/events", "/apis/apps/v1/deployments", "/apis/apps/v1/replicasets",
              "/apis/metrics.k8s.io/v1beta1/nodes", "/apis/metrics.k8s.io/v1beta1/pods"]
    json.dump({p: get(p) for p in paths}, open(API, "w"), indent=0)


if __name__ == "__main__":
    record(sys.argv[2])
