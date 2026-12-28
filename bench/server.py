"""A Kubernetes API server made of recorded answers (data/api.json) and a pod list of any size, so
the command line and the app can be measured without a cluster. Bodies over 128 KB go out in gzip
to a client that takes it, as the real one does.

    server.py --record PORT_OF_KUBECTL_PROXY    makes data/api.json (kubectl proxy of the kind cluster)
    Server({"/api/v1/pods": bytes})             starts it in its own process; .url, .stop()
"""
import gzip, json, multiprocessing, os, socket, sys, threading, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = f"{HERE}/data/api.json"


def answer(status, body, packed):
    head = f"HTTP/1.1 {status}\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\n"
    return (head + ("Content-Encoding: gzip\r\n" if packed else "") + "\r\n").encode() + body


def serve(listener, bodies):
    ready = {}
    for path, body in bodies.items():
        body = body if isinstance(body, bytes) else body.encode()
        plain = answer("200 OK", body, False)
        ready[path] = (plain, answer("200 OK", gzip.compress(body, 1), True) if len(body) > 128 * 1024 else plain)
    missing = answer("404 Not Found", b'{"kind":"Status","apiVersion":"v1","status":"Failure","reason":"NotFound","message":"not recorded","code":404}', False)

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
            path = head.split(b" ", 2)[1].decode().partition("?")[0]
            pair = ready.get(path)
            try:
                c.sendall(missing if pair is None else pair[b"gzip" in head.lower()])
            except OSError:
                return c.close()

    while True:
        threading.Thread(target=client, args=(listener.accept()[0],), daemon=True).start()


class Server:
    def __init__(self, extra):
        listener = socket.create_server(("127.0.0.1", 0), backlog=256)
        self.url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        bodies = {**json.load(open(API)), **extra}
        self.process = multiprocessing.get_context("fork").Process(target=serve, args=(listener, bodies), daemon=True)
        self.process.start()
        listener.close()

    def kubeconfig(self, path):
        open(path, "w").write(f'''apiVersion: v1
kind: Config
current-context: bench
clusters: [{{name: bench, cluster: {{server: "{self.url}"}}}}]
users: [{{name: bench, user: {{}}}}]
contexts: [{{name: bench, context: {{cluster: bench, user: bench, namespace: default}}}}]
''')
        return path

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
