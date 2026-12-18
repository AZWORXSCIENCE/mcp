"""Controlled local stdio JSON-RPC pilot; no network or agent execution."""
import sys, threading, time
from producer import Producer, Rejected, strict, canonical, LIMIT
VERSION="2026-07-28"
P="io.modelcontextprotocol/"
INFO={"name":"azworxscience-mcp-pilot","version":"0.1.0"}
CAPS={"resources":{"subscribe":False,"listChanged":False},"tools":{"listChanged":False}}
SNAP_URI="azworx://knowledge-graph/snapshots/kg-snapshot.mission10/metadata"
def err(i,code,msg,data=None):
    e={"code":code,"message":msg}
    if data is not None:e["data"]=data
    return {"jsonrpc":"2.0","id":i,"error":e}
class Server:
    def __init__(self,producer):
        self.producer=producer
        self.resources={SNAP_URI:producer.metadata()}
        for key in producer.records:
            prefix="synthetic-runs" if key.startswith("run.") else "synthetic-records"
            self.resources[f"azworx://agents/{prefix}/{key}/summary"]=producer.record(key)
    def handle(self,raw,*,deadline=None,cancelled=lambda:False):
        i=None
        try: m=strict(raw)
        except Rejected as e:return err(None,-32700 if e.code=="INVALID_JSON" else -32600,"Invalid message")
        if not isinstance(m,dict) or m.get("jsonrpc")!="2.0" or set(m)-{"jsonrpc","id","method","params"} or not isinstance(m.get("method"),str): return err(None,-32600,"Invalid request")
        i=m.get("id"); method=m["method"]
        if "id" not in m:return None
        if type(i) not in (int,str):return err(None,-32600,"Invalid request")
        if method not in ("server/discover","resources/list","resources/read","tools/list","tools/call"):return err(i,-32601,"Method not found")
        params=m.get("params",{})
        if not isinstance(params,dict):return err(i,-32602,"Invalid params")
        meta=params.get("_meta")
        if not isinstance(meta,dict) or not isinstance(meta.get(P+"clientCapabilities"),dict) or not isinstance(meta.get(P+"protocolVersion"),str):return err(i,-32602,"Invalid params")
        if meta[P+"protocolVersion"]!=VERSION:return err(i,-32022,"Unsupported protocol version",{"supported":[VERSION],"requested":meta[P+"protocolVersion"] if len(meta[P+"protocolVersion"])<=32 else "invalid"})
        expected={"resources/read":{"uri"},"tools/call":{"name","arguments"}}.get(method,set())
        if set(params)-{"_meta"}!=expected:return err(i,-32602,"Invalid params")
        try:
            if cancelled():return None
            if method=="server/discover":result={"supportedVersions":[VERSION],"serverInfo":INFO,"capabilities":CAPS}
            elif method=="resources/list":result={"resources":[{"uri":u,"name":u.rsplit("/",2)[-2],"mimeType":"application/json"} for u in sorted(self.resources)]}
            elif method=="tools/list":result={"tools":[{"name":"graph.query","description":"Read-only pinned graph query","inputSchema":self.producer.spec_schema,"outputSchema":self.producer.result_schema,"annotations":{"readOnlyHint":True,"destructiveHint":False,"openWorldHint":False}}]}
            elif method=="resources/read":
                u=params["uri"]
                if not isinstance(u,str) or u not in self.resources:return err(i,-32602,"Resource not found")
                result={"contents":[{"uri":u,"mimeType":"application/json","text":canonical(self.resources[u]).decode()}]}
            else:
                if params["name"]!="graph.query":return err(i,-32602,"Tool not found")
                value=self.producer.query(params["arguments"],deadline=deadline,cancelled=cancelled)
                result={"structuredContent":value,"content":[{"type":"text","text":canonical(value).decode()}],"isError":value["status"] not in ("OK","OK_EMPTY","OK_TRUNCATED")}
            if cancelled():return None
            if deadline is not None and time.monotonic()>=deadline:return err(i,-32603,"Request deadline exceeded")
            result.update(resultType="complete",_meta={P+"serverInfo":INFO})
            if method in ("server/discover","resources/list","resources/read","tools/list"):result.update(ttlMs=300000,cacheScope="private")
            out={"jsonrpc":"2.0","id":i,"result":result}
            return out if len(canonical(out))<=LIMIT else err(i,-32603,"Response limit")
        except Rejected as e:
            if e.code=="CANCELLED":return None
            if e.code in ("INVALID_INPUT","SNAPSHOT_MISMATCH"):return err(i,-32602,"Invalid query")
            return err(i,-32603,"Request failed")
        except Exception:return err(i,-32603,"Internal error")

def serve(server,source,sink):
    lock=threading.Lock(); active={}; workers=[]
    def emit(value):
        if value is not None:sink.write(canonical(value)+b"\n");sink.flush()
    def work(raw,i,event):
        try:
            out=server.handle(raw,deadline=time.monotonic()+2,cancelled=event.is_set)
            with lock:
                if not event.is_set():emit(out)
        except OSError:
            pass
        finally:
            with lock:active.pop(i,None)
    while True:
        raw=source.readline(65537)
        if not raw:break
        if len(raw)>65536 or not raw.endswith(b"\n"):
            with lock:emit(err(None,-32600,"Invalid frame"))
            break
        try:m=strict(raw)
        except Rejected:
            with lock:emit(server.handle(raw))
            continue
        if isinstance(m,dict) and m.get("method")=="notifications/cancelled" and m.get("jsonrpc")=="2.0" and "id" not in m:
            params=m.get("params"); target=params.get("requestId") if isinstance(params,dict) else None
            with lock:
                if type(target) in (str,int) and target in active:active[target].set()
            continue
        i=m.get("id") if isinstance(m,dict) else None
        if type(i) not in (str,int):
            with lock:emit(server.handle(raw))
            continue
        with lock:
            workers[:]=[t for t in workers if t.is_alive()]
            if i in active or len(active)>=4:emit(err(i,-32603,"Request unavailable"));continue
            flag=threading.Event();active[i]=flag
            t=threading.Thread(target=work,args=(raw,i,flag));workers.append(t);t.start()
    for t in workers:t.join()
if __name__=="__main__":
    try:serve(Server(Producer(*sys.argv[1:])),sys.stdin.buffer,sys.stdout.buffer)
    except (Rejected,ValueError,OSError):sys.exit(1)
