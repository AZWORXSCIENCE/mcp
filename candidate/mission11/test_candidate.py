import json,os,sys,unittest,subprocess,time
from pathlib import Path
from unittest.mock import patch
from producer import Producer,SNAPSHOT,canonical
from mcp_server import Server,VERSION,P,SNAP_URI
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=Producer(os.environ["KG_ROOT"],os.environ["AGENTS_ROOT"]);cls.s=Server(cls.p);cls.cid=cls.p.snapshot["topological_order"][0]
    def msg(self,method,params=None,version=VERSION):
        return dict(jsonrpc="2.0",id=1,method=method,params=dict(params or {},_meta={P+"protocolVersion":version,P+"clientCapabilities":{}}))
    def call(self,method,params=None,**kw):return self.s.handle(canonical(self.msg(method,params)),**kw)
    def spec(self,op="get_node",**kw):
        q=dict(contract_id="knowledge-graph.query-spec.v0.1",schema_version="0.1.0",snapshot_sha256=SNAPSHOT,operation=op,concept_id=self.cid,max_depth=0 if op=="get_node" else 4,max_results=1 if op=="get_node" else 32);q.update(kw);return q
    def query(self,op="get_node",**kw):return self.call("tools/call",{"name":"graph.query","arguments":self.spec(op,**kw)})
    def test_MCP_01(self):
        self.assertEqual(self.call("server/discover")["result"]["supportedVersions"],[VERSION]);self.assertEqual(self.s.handle(canonical(self.msg("server/discover",version="1900")))["error"]["code"],-32022);self.assertEqual(self.call("initialize")["error"]["code"],-32601)
    def test_MCP_02(self):
        self.assertEqual(set(self.call("server/discover")["result"]["capabilities"]),{"tools","resources"});self.assertEqual([t["name"] for t in self.call("tools/list")["result"]["tools"]],["graph.query"])
    def test_MCP_03(self):
        r=self.call("resources/list");self.assertEqual(r,self.call("resources/list"));self.assertEqual([x["uri"] for x in r["result"]["resources"]],sorted(self.s.resources))
    def test_MCP_04(self):
        d=json.loads(self.call("resources/read",{"uri":SNAP_URI})["result"]["contents"][0]["text"]);self.assertEqual(d,self.p.metadata())
    def test_MCP_05(self):
        for u in ("file:///etc/passwd","https://example.invalid","../x"):self.assertEqual(self.call("resources/read",{"uri":u})["error"]["code"],-32602)
    def test_MCP_06(self):self.assertEqual(self.query()["result"]["structuredContent"]["ordered_concept_ids"],[self.cid])
    def test_MCP_07(self):
        for op in ("prerequisites","dependents","learning_order"):self.assertEqual(self.query(op)["result"]["structuredContent"],self.p.graph.query(self.p.snapshot,self.spec(op)))
    def test_MCP_08(self):
        self.assertEqual(self.query("prerequisites")["result"]["structuredContent"]["status"],"OK_EMPTY");self.assertEqual(self.query(concept_id="math.unknown.concept")["result"]["structuredContent"]["status"],"UNKNOWN_CONCEPT")
    def test_MCP_09(self):
        d=self.query("dependents",max_results=1)["result"]["structuredContent"];self.assertTrue(d["truncated"]);self.assertEqual(d,self.p.graph.query(self.p.snapshot,self.spec("dependents",max_results=1)))
    def test_MCP_10(self):
        for q in (dict(snapshot_sha256="0"*64),dict(schema_version="9")):self.assertEqual(self.query(**q)["error"]["code"],-32602)
    def test_MCP_11(self):
        for raw in (b'{',b'{"id":1,"id":2}',b'[]',b' '*65537,b'{"n":NaN}'):self.assertIn(self.s.handle(raw)["error"]["code"],(-32700,-32600))
    def test_MCP_12(self):
        for tool in ("shell.execute","agent.run","filesystem.write"):self.assertEqual(self.call("tools/call",{"name":tool,"arguments":{}})["error"]["code"],-32602)
    def test_MCP_13(self):
        for uri,d in self.s.resources.items():self.assertEqual(json.loads(self.call("resources/read",{"uri":uri})["result"]["contents"][0]["text"]),d)
        self.assertEqual(len(self.call("tools/list")["result"]["tools"]),1)
    def test_MCP_14(self):
        msg=canonical(self.msg("tools/call",{"name":"graph.query","arguments":self.spec()}))
        self.assertIsNone(self.s.handle(msg,cancelled=lambda:True));self.assertEqual(self.s.handle(msg,deadline=time.monotonic()-1)["error"]["code"],-32603)
        self.assertEqual(self.query(max_depth=99)["error"]["code"],-32602)
        with patch("mcp_server.LIMIT",10):self.assertEqual(self.query()["error"]["code"],-32603)
        state=iter((False,False,True))
        self.assertIsNone(self.s.handle(msg,cancelled=lambda:next(state,True)))
    def test_MCP_15(self):
        with patch.object(self.p,"query",side_effect=RuntimeError("private trace")):self.assertEqual(self.query()["error"],{"code":-32603,"message":"Internal error"})
    def test_MCP_16(self):
        cmd=[sys.executable,str(Path(__file__).with_name("mcp_server.py")),os.environ["KG_ROOT"],os.environ["AGENTS_ROOT"]]
        p=subprocess.run(cmd,input=canonical(self.msg("server/discover"))+b"\n",capture_output=True,timeout=10)
        self.assertEqual(p.returncode,0);self.assertEqual(p.stderr,b"");self.assertEqual(json.loads(p.stdout),self.call("server/discover"))
if __name__=="__main__":unittest.main()
