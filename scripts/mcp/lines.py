"""Sends the same lines to the Rust and the Blood server and shows where the answers differ."""
import re,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import probe,both
from concurrent.futures import ThreadPoolExecutor
RUST=[both.RUST]; BLOOD=[both.OURS]
ex2=ThreadPoolExecutor(8)
# Each program has a version of its own.
def plain(x): return re.sub(r'("name":"nauvi","version":")[\d.]+',r"\1",str(x))
def one(n):
    f=ex2.submit(probe.run,RUST,probe.CASES[n]); b=probe.run(BLOOD,probe.CASES[n]); return n,f.result(),b
if __name__=="__main__":
    names=[n for n in probe.CASES if not sys.argv[1:] or n in sys.argv[1:]]; bad=same=0
    with ThreadPoolExecutor(8) as ex:
        for n,(ra,ca,ea),(rb,cb,eb) in ex.map(one,names):
            if ca!=cb: print("==",n,"exit",ca,cb,ea[:200],eb[:200]); bad+=1
            if len(ra)!=len(rb): print("==",n,"steps",len(ra),len(rb)); bad+=1
            for (l,x),(_,y) in zip(ra,rb):
                if plain(x)==plain(y): same+=1
                else:
                    bad+=1; print("==",n,"\n  sent ",str(l)[:200]);
                    i=next((k for k,(p,q) in enumerate(zip(str(x),str(y))) if p!=q),0); i=max(0,i-60)
                    print("  rust ",str(x)[i:i+300]); print("  blood",str(y)[i:i+300])
    print(same,"same,",bad,"different"); sys.exit(bad>0)
