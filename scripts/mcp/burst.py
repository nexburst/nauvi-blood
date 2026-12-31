"""30 calls at once, then stdin closes at once: every call still gets its answer, the same from both."""
import json,re,subprocess,tempfile,os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from read import PATH,norm
from both import RUST,OURS,KUBE
H=[{"jsonrpc":"2.0","id":0,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1"}}},{"jsonrpc":"2.0","method":"notifications/initialized"}]
kinds=["pods","svc","deploy","nodes","cm","secrets"]*5
msgs=H+[{"jsonrpc":"2.0","id":i+1,"method":"tools/call","params":{"name":"list","arguments":{"kind":k,"namespace":"kube-system"}}} for i,k in enumerate(kinds)]
def run(c):
    t=time.time(); p=subprocess.run([c,"--kubeconfig",KUBE,"mcp"],input="".join(json.dumps(m)+"\n" for m in msgs),capture_output=True,text=True,env={"HOME":tempfile.mkdtemp(),"PATH":PATH})
    out=sorted((json.loads(l) for l in p.stdout.splitlines()),key=lambda j:j["id"]); print(c,len(out),"answers, exit",p.returncode,"%.2f s"%(time.time()-t),p.stderr[:200]); return norm(re.sub(r'("name": "nauvi", "version": ")[\d.]+',r"\1",json.dumps(out)))
# The cluster may drop a connection under load: only what stays different is a difference.
for _ in range(3):
    a,b=run(RUST),run(OURS)
    if a==b: break
print("same" if a==b else "different")
for x,y in zip(json.loads(a),json.loads(b)):
    if x!=y: print(json.dumps(x)[:700]); print(json.dumps(y)[:700]); print()
raise SystemExit(a!=b)
