"""Inputs of the benchmarks, made from the 18 pods of the kind demo cluster (data/pods.json)."""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = json.load(open(f"{HERE}/data/pods.json"))


def pods(n):
    items = []
    for i in range(n):
        p = copy.deepcopy(SEED["items"][i % len(SEED["items"])])
        p["metadata"]["name"] += f"-{i:05d}"
        p["metadata"]["uid"] = f"00000000-0000-4000-8000-{i:012d}"
        p["metadata"]["resourceVersion"] = str(100000 + i)
        items.append(p)
    return json.dumps({**SEED, "items": items}, separators=(",", ":"))


def manifest(n):
    docs = []
    for i in range(n):
        docs.append(f"""---
# Source: demo/templates/web.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-{i}
  labels:
    app.kubernetes.io/name: web
    app.kubernetes.io/instance: "r{i}"
spec:
  replicas: {i % 5}
  selector:
    matchLabels: {{app: web-{i}}}
  template:
    spec:
      containers:
        - name: web
          image: "nginx:1.27"
          args: ["-c", "echo hello; sleep {i}"]
          resources:
            limits:
              memory: 64Mi
---
# Source: demo/templates/secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: token-{i}
type: Opaque
data:
  password: c2VjcmV0LXZhbHVl
  user: YWRtaW4=
stringData:
  note: |
    first line {i}
    second line
""")
    return "".join(docs)


def kubeconfig(n):
    out = ["apiVersion: v1\nkind: Config\ncurrent-context: ctx-0\npreferences: {}\nclusters:\n"]
    ca = "TFMwdExTMUNSVWRKVGlC" * 60
    for i in range(n):
        out.append(f"- name: cluster-{i}\n  cluster:\n    server: https://10.0.{i // 250}.{i % 250}:6443\n    certificate-authority-data: {ca}\n")
    out.append("users:\n")
    for i in range(n):
        out.append(f"- name: user-{i}\n  user:\n    token: token-{i:08d}\n")
    out.append("contexts:\n")
    for i in range(n):
        out.append(f"- name: ctx-{i}\n  context:\n    cluster: cluster-{i}\n    user: user-{i}\n    namespace: team-{i % 7}\n")
    return "".join(out)


def write(folder):
    os.makedirs(folder, exist_ok=True)
    made = {}
    for name, text in {
        "pods-100.json": lambda: pods(100), "pods-1000.json": lambda: pods(1000), "pods-10000.json": lambda: pods(10000),
        "manifest-200.yaml": lambda: manifest(200), "kubeconfig-300.yaml": lambda: kubeconfig(300),
    }.items():
        path = f"{folder}/{name}"
        if not os.path.exists(path):
            open(path, "w").write(text())
        made[name] = path
    return made


if __name__ == "__main__":
    for name, path in write(sys.argv[1]).items():
        print(f"{os.path.getsize(path):>10}  {path}")
