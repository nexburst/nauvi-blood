"""Sends raw lines to a server, waiting a little after each; prints what comes back."""
import json,subprocess,sys,tempfile,threading,queue,os,time
def run(cmd, lines, wait=0.06, kube="/nonexistent/kubeconfig", extra=(), start_wait=0.3):
    home=tempfile.mkdtemp()
    p=subprocess.Popen(cmd+["--kubeconfig",kube,"mcp",*extra],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"HOME":home,"PATH":os.environ["PATH"]})
    out=[]
    def rd():
        for l in p.stdout: out.append(l.decode().rstrip("\n"))
    t=threading.Thread(target=rd,daemon=True); t.start()
    res=[]
    for l in lines:
        n=len(out)
        try:
            p.stdin.write((l+"\n").encode() if isinstance(l,str) else l); p.stdin.flush()
        except BrokenPipeError: res.append((l,["<pipe closed>"])); break
        time.sleep(wait if res else start_wait)
        res.append((l,out[n:]))
        if p.poll() is not None: res.append(("<exited>",[str(p.returncode)])); break
    try: p.stdin.close()
    except BrokenPipeError: pass
    try: p.wait(5)
    except subprocess.TimeoutExpired: p.kill(); res.append(("<did not exit>",[]))
    t.join(1)
    return res,p.returncode,p.stderr.read().decode()
INIT='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}'
READY='{"jsonrpc":"2.0","method":"notifications/initialized"}'
def init(v): return INIT.replace("2025-06-18",v)
# Left out: a number no f64 holds (1e999), which the original answers with nothing and we read as infinity (PARITY.md).
CASES={
 "normal":[INIT,READY,'{"jsonrpc":"2.0","id":2,"method":"ping"}','{"jsonrpc":"2.0","id":"a","method":"ping","params":{}}','{"jsonrpc":"2.0","id":3,"method":"no/such","params":{}}','{"jsonrpc":"2.0","id":3,"method":"no/such"}',
   '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"exec","arguments":{}}}','{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"exec"}}','{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{}}','{"jsonrpc":"2.0","id":4,"method":"tools/call"}','{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"get","arguments":[1]}}',
   '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"list","arguments":{"kind":"pods"}}}','{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"scale","arguments":{}}}',
   '{"jsonrpc":"2.0","id":6,"method":"resources/list","params":{}}','{"jsonrpc":"2.0","id":6,"method":"resources/list"}','{"jsonrpc":"2.0","id":6,"method":"resources/templates/list"}','{"jsonrpc":"2.0","id":6,"method":"prompts/list"}','{"jsonrpc":"2.0","id":6,"method":"prompts/get","params":{"name":"x"}}','{"jsonrpc":"2.0","id":6,"method":"resources/read","params":{"uri":"x"}}','{"jsonrpc":"2.0","id":6,"method":"resources/subscribe","params":{"uri":"x"}}','{"jsonrpc":"2.0","id":6,"method":"resources/unsubscribe","params":{"uri":"x"}}','{"jsonrpc":"2.0","id":6,"method":"logging/setLevel","params":{"level":"info"}}','{"jsonrpc":"2.0","id":6,"method":"logging/setLevel","params":{"level":"x"}}','{"jsonrpc":"2.0","id":6,"method":"completion/complete","params":{"ref":{"type":"ref/prompt","name":"x"},"argument":{"name":"a","value":"b"}}}','{"jsonrpc":"2.0","id":6,"method":"tasks/list"}','{"jsonrpc":"2.0","id":6,"method":"tasks/get","params":{"taskId":"x"}}','{"jsonrpc":"2.0","id":6,"method":"tasks/result","params":{"taskId":"x"}}','{"jsonrpc":"2.0","id":6,"method":"tasks/cancel","params":{"taskId":"x"}}','{"jsonrpc":"2.0","id":6,"method":"server/discover"}','{"jsonrpc":"2.0","id":6,"method":"server/discover","params":{}}',
   INIT,init("2024-11-05"),'{"jsonrpc":"2.0","id":7,"method":"tools/list","params":{"cursor":"zz"}}'],
 "odd":[INIT,READY,'not json','{"a":1}','{"jsonrpc":"2.0","id":2}','[]','5','null','""','','   ','{"jsonrpc":"1.0","id":2,"method":"ping"}','{"id":2,"method":"ping"}','{"jsonrpc":"2.0","id":null,"method":"ping"}','{"jsonrpc":"2.0","id":1.5,"method":"ping"}','{"jsonrpc":"2.0","id":-7,"method":"ping"}','{"jsonrpc":"2.0","id":true,"method":"ping"}','{"jsonrpc":"2.0","id":2,"method":5}','{"jsonrpc":"2.0","id":2,"method":"ping","extra":1}','{"jsonrpc":"2.0","id":2,"method":"ping","params":[1]}','{"jsonrpc":"2.0","id":2,"method":"ping","params":null}','{"jsonrpc":"2.0","id":2,"method":"tools/list","params":null}','{"jsonrpc":"2.0","id":2,"method":"tools/list","params":[]}','{"jsonrpc":"2.0","method":"no/such/notification"}','{"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":2}}','{"jsonrpc":"2.0","id":9,"result":{}}','{"jsonrpc":"2.0","id":9,"error":{"code":1,"message":"x"}}','[{"jsonrpc":"2.0","id":2,"method":"ping"}]','{"jsonrpc":"2.0","id":2,"method":"ping"}\r','  {"jsonrpc":"2.0","id":3,"method":"ping"}  ','{"jsonrpc":"2.0","id":2,"method":"ping"','{"jsonrpc":"2.0","id":2,"method":"ping","method":"x"}',b'{"jsonrpc":"2.0","id":2,"method":"pi\xffng"}\n','{"jsonrpc":"2.0","id":88,"method":"ping"}'],
}
for v in ["2024-11-05","2025-03-26","2025-06-18","2025-11-25","2026-06-18","2020-01-01","x",""]: CASES["version "+v]=[init(v),READY,'{"jsonrpc":"2.0","id":2,"method":"ping"}']
CASES["ping first"]=['{"jsonrpc":"2.0","id":2,"method":"ping"}',INIT,READY,'{"jsonrpc":"2.0","id":2,"method":"ping"}']
CASES["list first"]=['{"jsonrpc":"2.0","id":2,"method":"tools/list"}',INIT]
CASES["note first"]=[READY,INIT]
CASES["bad first"]=['junk',INIT]
CASES["no initialized"]=[INIT,'{"jsonrpc":"2.0","id":2,"method":"ping"}','{"jsonrpc":"2.0","id":2,"method":"ping"}',READY]
CASES["init no params"]=['{"jsonrpc":"2.0","id":1,"method":"initialize"}']
CASES["init no version"]=['{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"capabilities":{},"clientInfo":{"name":"t","version":"1"}}}']
CASES["init no client"]=['{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{}}}']
CASES["init no caps"]=['{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","clientInfo":{"name":"t","version":"1"}}}']
CASES["eof"]=[]

def M(v,caps='{}',x=''): return '"_meta":{"io.modelcontextprotocol/protocolVersion":%s,"io.modelcontextprotocol/clientCapabilities":%s%s}'%(v,caps,x)
N='"2026-07-28"'
def rq(i,m,meta,rest=''): return '{"jsonrpc":"2.0","id":%s,"method":"%s","params":{%s%s}}'%(i,m,meta,rest)
CALL=',"name":"exec","arguments":{}'
REST=[rq(2,"ping",M(N)),rq(3,"ping",M('"2025-06-18"')),'{"jsonrpc":"2.0","id":4,"method":"ping"}',rq(5,"tools/list",M('"2025-06-18"')),rq(6,"tools/call",M(N),CALL),rq(7,"tools/call",M('"2025-06-18"'),CALL),rq(8,"tools/list",M('"1999"')),rq(9,"server/discover",M(N)),rq(10,"server/discover",M('"2025-06-18"')),rq(11,"resources/list",M(N)),rq(12,"no/such",M(N)),rq(13,"tools/call",M(N,'5'),CALL),rq(14,"tools/call",'"_meta":{"io.modelcontextprotocol/protocolVersion":"2025-06-18"}',CALL),rq(15,"tools/call",'"_meta":{"io.modelcontextprotocol/protocolVersion":5}',CALL),rq(16,"tools/call",'"_meta":{"progressToken":1}',CALL),rq(17,"subscriptions/listen",M(N)),rq(18,"subscriptions/listen",M(N),',"notifications":{}'),rq(19,"resources/subscribe",M(N),',"uri":"x"'),rq(20,"tasks/get",M(N),',"taskId":"x"'),rq(21,"tools/call",'"_meta":5',CALL),rq(22,"skills/list",M(N)),INIT,rq(23,"tools/call",M('"2026-07-27"'),CALL)]
CASES["modern"]=[rq(1,"tools/call",M(N),CALL)]+REST
CASES["modern old version"]=[rq(1,"tools/call",M('"2025-06-18"'),CALL)]+REST
CASES["modern list"]=[rq(1,"tools/list",M(N))]
CASES["modern in session"]=[INIT,READY]+REST
CASES["modern probe"]=[rq(1,"server/discover",M(N)),rq(1,"server/discover",M('"2025-06-18"')),rq(1,"server/discover",M('"1999"')),rq(1,"tools/list",M('"1999"')),rq(1,"tools/list",M(N,'5')),rq(1,"tools/list",M('5')),rq(1,"ping",M(N)),'{"jsonrpc":"2.0","id":2,"method":"no/such"}','{"jsonrpc":"2.0","id":2,"result":{}}']
CASES["error first"]=['{"jsonrpc":"2.0","id":9,"error":{"code":1,"message":"x"}}']
CASES["custom note first"]=['{"jsonrpc":"2.0","method":"no/such","params":{"a":[1,"b"]}}']
CASES["cancel"]=[INIT,READY,'{"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":4}}\n{"jsonrpc":"2.0","id":4,"method":"ping"}']
OK='{"jsonrpc":"2.0","id":2,"method":"%s"%s}'
CASES["edge"]=[INIT,READY]+['{"jsonrpc":"2.0","id":2,"method":"ping","params":5}','{"jsonrpc":"2.0","id":2,"method":"ping","params":"x"}','{"jsonrpc":"2.0","id":2,"method":"no/such","params":[1]}','{"jsonrpc":"2.0","id":2,"method":"no/such","params":5}','{"jsonrpc":"2.0","id":2,"method":"ping","params":{"_meta":null}}','{"jsonrpc":"2.0","id":2,"method":"no/such","params":{"_meta":5}}',
 '{"jsonrpc":"2.0","id":2,"method":"initialize"}','{"jsonrpc":"2.0","id":2,"method":"initialize","params":{}}','{"jsonrpc":"2.0","id":2,"id":3,"method":"ping"}','{"jsonrpc":"2.0","jsonrpc":"2.0","id":3,"method":"ping"}','{"jsonrpc":"2.0","id":3,"method":"ping","params":{},"params":{}}','{"jsonrpc":"2.0","id":3,"method":"ping","extra":1,"extra":2}',
 '{"jsonrpc":"2.0","id":3,"method":"tools/list","params":{"cursor":5}}','{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":5}}','{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"exec","arguments":null}}','{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"exec","arguments":"x"}}','{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"exec","extra":1}}','{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"exec","name":"get"}}','{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"exec","requestState":5}}',
 '{"jsonrpc":"2.0","id":9223372036854775807,"method":"ping"}','{"jsonrpc":"2.0","id":9223372036854775808,"method":"ping"}','{"jsonrpc":"2.0","id":1e3,"method":"ping"}','{"jsonrpc":"2.0","id":"\\u00e9\\n\\"\\u2028\\u007f/\\/","method":"ping"}','{"jsonrpc":"2.0","id":"","method":"ping"}','{"jsonrpc":"2.0","id":-0,"method":"ping"}',
 '{"jsonrpc":"2.0","id":3,"method":"\\ud800"}','{"jsonrpc":"2.0","id":3,"method":"\\x"}','{"jsonrpc":"2.0","id":3,"method":"a\\u0001\\ud83d\\ude00é"}','{"jsonrpc":"2.0","id":3,"method":""}','{"jsonrpc":"2.0","id":3,"method":null}','{"jsonrpc":"2.0","id":3,"method":null,"result":{}}','{"jsonrpc":"2.0","id":3,"result":{},"error":{"code":1,"message":"x"}}','{"jsonrpc":"2.0","result":{}}','{"jsonrpc":"2.0","error":{"code":1,"message":"x"}}','{"jsonrpc":"2.0","error":{"code":"1","message":"x"}}','{"jsonrpc":"2.0","id":3,"result":5}','{"jsonrpc":"2.0","id":3,"result":null}','{"jsonrpc":"2.0","id":3,"error":{"code":1}}',
 '{"jsonrpc":2.0,"id":3,"method":"ping"}','{"jsonrpc":"2.0","id":3,"method":"notifications/initialized"}','{"jsonrpc":"2.0","method":"ping"}','{"jsonrpc":"2.0","method":"notifications/x","params":[1]}','{"jsonrpc":"2.0","method":"notifications/cancelled"}','{"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":null}}','{"jsonrpc":"2.0","method":"tools/call","params":{"name":"exec"}}','{"jsonrpc":"2.0","id":3,"method":"ping"} x','{"jsonrpc":"2.0","id":3,"method":"ping"}{"jsonrpc":"2.0","id":4,"method":"ping"}','\ufeff{"jsonrpc":"2.0","id":3,"method":"ping"}','{"jsonrpc":"2.0","id":3,"method":"ping","x":'+"["*100+"]"*100+'}','{"jsonrpc":"2.0","id":3,"method":"ping","x":'+"["*200+"]"*200+'}','{"jsonrpc":"2.0","id":3,"method":"ping","x":01}']
CASES["init twice then modern"]=[INIT,INIT.replace("2025-06-18","2026-07-28"),'{"jsonrpc":"2.0","id":2,"method":"ping"}','{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"exec"}}']
for n,p in {"caps null":'"protocolVersion":"2025-06-18","capabilities":null,"clientInfo":{"name":"t","version":"1"}',"caps roots 5":'"protocolVersion":"2025-06-18","capabilities":{"roots":5},"clientInfo":{"name":"t","version":"1"}',"caps x 5":'"protocolVersion":"2025-06-18","capabilities":{"x":5,"roots":null},"clientInfo":{"name":"t","version":"1"}',"client no version":'"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t"}',"version 5":'"protocolVersion":5,"capabilities":{},"clientInfo":{"name":"t","version":"1"}',"title 5":'"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1","title":5}'}.items():
    CASES["init "+n]=['{"jsonrpc":"2.0","id":1,"method":"initialize","params":{'+p+'}}']
CASES["last line without newline"]=[INIT,b'{"jsonrpc":"2.0","id":2,"method":"ping"}']
CASES["discover then session"]=[rq(1,"server/discover",M(N)),INIT,'{"jsonrpc":"2.0","id":2,"method":"ping"}']
CASES["empty lines first"]=['','{}','5','not json',INIT]
if __name__=="__main__":
    cmd=sys.argv[1:2]; only=sys.argv[2:]
    from concurrent.futures import ThreadPoolExecutor
    names=[n for n in CASES if not only or n in only]
    with ThreadPoolExecutor(6) as ex:
        for n,(res,rc,err) in zip(names,ex.map(lambda n:run(cmd,CASES[n]),names)):
            print("==",n,"rc",rc)
            for l,o in res: print(" >",str(l)[:170]); [print("   <",x[:700]) for x in o]
            if err: print("   stderr:",err[:1500])
