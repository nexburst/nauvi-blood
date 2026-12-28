"""Calls the tools of both servers on the kind cluster and shows where the answers differ (ages aside)."""
import json,subprocess,sys,tempfile,os,re,time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from both import RUST,OURS,KUBE
PATH=os.environ["PATH"]
class S:
    def __init__(s,cmd,*extra,kube=KUBE,home=None):
        s.home=home or tempfile.mkdtemp(); s.n=1
        s.p=subprocess.Popen([cmd,"--kubeconfig",kube,"mcp",*extra],stdin=subprocess.PIPE,stdout=subprocess.PIPE,env={"HOME":s.home,"PATH":PATH})
        s.ask("initialize",{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1"}})
    def ask(s,m,params):
        s.n+=1; s.p.stdin.write((json.dumps({"jsonrpc":"2.0","id":s.n,"method":m,"params":params})+"\n").encode()); s.p.stdin.flush()
        return s.p.stdout.readline().decode().rstrip("\n")
    def call(s,name,args): return s.ask("tools/call",{"name":name,"arguments":args})
    def close(s): s.p.stdin.close(); return s.p.wait(10)
def servers(*extra,**k): return S(RUST,*extra,**k),S(OURS,*extra,**k)
AGE=re.compile(r"\b\d+(?:d|h|m|s)(?:\d+(?:h|m|s))?\b *")
def norm(x): return AGE.sub("~",x)
READ=[]
def r(tool,/,**a): READ.append((tool,a))
for k in ["pods","po","deploy","svc","nodes","ns","cm","secrets","events","crd","sts","ds","rs","jobs","cronjobs","ing","pvc","pv","sa","roles","clusterroles","rolebindings","endpoints","endpointslices","leases","apiservices","sc","priorityclasses","nosuch","Pod","pods.v1","deployments.apps"]:
    r("list",kind=k); r("list",kind=k,namespace="demo",compact=True)
r("list",kind="pods",limit=2); r("list",kind="pods",limit=0); r("list",kind="pods",limit=9999); r("list",kind="pods",columns=["name","Status"," last "]); r("list",kind="pods",columns=["ip"]); r("list",kind="pods",columns=[]); r("list",kind="pods",label_selector="app=web"); r("list",kind="pods",label_selector="app in (web),x!=y"); r("list",kind="pods",label_selector="=="); r("list",kind="pods",field_selector="status.phase=Running",namespace="demo"); r("list",kind="pods",field_selector="a.b=c"); r("list",kind="pods",namespace="nope"); r("list",kind="nodes",namespace="nope"); r("list",kind="pods",namespace=""); r("list",kind="pods/x"); r("list",kind=""); r("list",kind="pods",namespace="a/b")
for t in ["get","describe"]:
    for k,n,ns in [("deploy","web","demo"),("svc","web","demo"),("pod/x",None,"demo"),("pod",None,"demo"),("pod/web","x",None),("ns","demo",None),("ns/kube-system",None,"demo"),("deploy","web",None),("deploy","web",""),("node","nauvi-blood-control-plane",None),("cm","kube-root-ca.crt","demo"),("cm","coredns","kube-system"),("deploy","coredns","kube-system"),("ds","kube-proxy","kube-system"),("nosuch","x",None),("sa","default","demo"),("clusterrole","cluster-admin",None),("pods/",None,None),("crd","x",None),("svc","kubernetes","default"),("deploy","hungry","default"),("lease","kube-scheduler","kube-system")]:
        a={"kind":k}
        if n is not None: a["name"]=n
        if ns is not None: a["namespace"]=ns
        r(t,**a)
for a in [dict(target="deploy/web",namespace="demo"),dict(target="deploy/web",namespace="demo",tail=1),dict(target="logger",namespace="demo",tail=3),dict(target="multi",namespace="demo"),dict(target="multi",namespace="demo",container="nope"),dict(target="crashed",namespace="demo",previous=True),dict(target="nope",namespace="demo"),dict(target="deploy/nope",namespace="demo"),dict(target="cm/x"),dict(target="deploy/"),dict(target="ds/kube-proxy",namespace="kube-system",tail=5),dict(target="deploy/coredns",namespace="kube-system",tail=0),dict(target="deploy/coredns",namespace="kube-system",since_seconds=1),dict(target="deploy/coredns",namespace="kube-system",since_seconds=0),dict(target="deploy/hungry"),dict(target="sts/x",namespace="demo"),dict(target="deploy/web",namespace="demo",previous=True)]: r("logs",**a)
for a in [{},dict(namespace="demo"),dict(namespace="demo",warnings_only=True),dict(kind="pod",name="crashed",namespace="demo"),dict(kind="deploy",name="hungry"),dict(kind="node",name="nauvi-blood-control-plane"),dict(kind="pod"),dict(name="x"),dict(limit=1),dict(limit=0),dict(namespace="nope"),dict(kind="nosuch",name="x")]: r("events",**a)
for a in [{},dict(resource="nodes"),dict(resource="x"),dict(sort_by="memory"),dict(sort_by="x"),dict(namespace="demo",limit=1),dict(namespace="nope"),dict(resource="pod"),dict(resource="node",sort_by="memory")]: r("top",**a)
for a in [{},dict(severity="bad\n"),dict(severity="HIGH"),dict(image="nginx"),dict(namespace="demo",fixable=True)]: r("image_vulnerabilities",**a)
for a in [{},dict(namespace="demo"),dict(namespace="default"),dict(kinds=["pods"]),dict(kinds=["po","nodes"]),dict(kinds=["x"]),dict(kinds=[]),dict(limit=1),dict(limit=0),dict(namespace="nope"),dict(namespace="demo",kinds=["nodes"])]: r("problems",**a)
BAD=[("get",dict()),("get",dict(kind=5)),("get",dict(kind=None)),("get",dict(kind=[1])),("get",dict(kind={"a":1})),("get",dict(kind=True)),("get",dict(kind=1.5)),("get",dict(kind=1.0)),("get",dict(kind=1e100)),("get",dict(kind=-3)),("get",dict(kind="pod",reveal=True)),("get",dict(kind="pod",name=5,aaa=1)),("get",dict(kind="pod",name=None,namespace=None)),
 ("list",dict(kind="pods",limit=-1)),("list",dict(kind="pods",limit=5000000000)),("list",dict(kind="pods",limit="5")),("list",dict(kind="pods",limit=1.5)),("list",dict(kind="pods",limit=None,columns=None,label_selector=None)),("list",dict(kind="pods",compact=None)),("list",dict(kind="pods",compact="yes\n\"é")),("list",dict(kind="pods",columns="x")),("list",dict(kind="pods",columns=["name",5])),("list",dict(kind="pods",columns=[None])),("list",dict(limit=5)),
 ("logs",dict(target="x",tail=18446744073709551615)),("logs",dict(target="x",tail=18446744073709551616)),("logs",dict(target="x",tail=-9223372036854775808)),("logs",dict(previous=1,target="x")),("events",dict(limit=18446744073709551615)),("events",dict(limit=-1)),("events",dict(limit=1e3)),("top",dict(limit="x")),("top",dict(x=1)),("problems",dict(x=1)),("problems",dict(kinds="pods")),("image_vulnerabilities",dict(limit=-1)),("image_vulnerabilities",dict(x=1)),("scale",dict(kind="deploy/x"))]
def show(tag,x,y):
    i=next((k for k,(p,q) in enumerate(zip(x,y)) if p!=q),min(len(x),len(y))); i=max(0,i-120)
    print("==",tag); print("  rust ",x[i:i+420]); print("  blood",y[i:i+420])
def part(cases):
    a,b=servers(); out=[]
    for n,args in cases:
        for t in range(3):
            with ThreadPoolExecutor(2) as ex: x,y=ex.map(lambda s:s.call(n,args),(a,b))
            if norm(x)==norm(y): break
            time.sleep(0.3)
        out.append(((n,args),norm(x),norm(y)))
    a.close(); b.close(); return out
if __name__=="__main__":
    want=sys.argv[1:]; cases=[c for c in READ+BAD if not want or c[0] in want]; same=bad=0
    with ThreadPoolExecutor(5) as ex:
        for res in ex.map(part,[cases[i::5] for i in range(5)]):
            for tag,x,y in res:
                if x==y: same+=1
                else: bad+=1; show(tag,x,y)
    a,b=servers(); x,y=(s.ask("tools/list",{}) for s in (a,b)); a.close(); b.close()
    if x==y: same+=1
    else: bad+=1; show("tools/list",x,y)
    print(same,"same,",bad,"different"); sys.exit(bad>0)
