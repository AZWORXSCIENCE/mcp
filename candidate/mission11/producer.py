"""Read-only adapter to a trusted, owner-provided Mission 10 checkout."""
import hashlib, json, sys, time
from pathlib import Path
from copy import deepcopy

SNAPSHOT="fd07a73557c00a6adc3dcb5a82a938a129caa99e6f51d9981f9509a6148c6abe"
KG_REV="22f3962e16039a17c5322560944c7ac31519da9d"
AG_REV="41d9b8170703e8fb27bbcccfcacbe9473e2d0344"
LIMIT=262144
class Rejected(Exception):
    def __init__(self, code): self.code=code

def canonical(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()

def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def strict(raw,limit=65536):
    if len(raw)>limit: raise Rejected("SIZE_LIMIT")
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d: raise Rejected("DUPLICATE_KEY")
            d[k]=v
        return d
    def invalid(_): raise Rejected("INVALID_JSON")
    try:
        obj=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=invalid)
        canonical(obj)
        stack=[(obj,0)]
        while stack:
            item,level=stack.pop()
            if level>16: raise Rejected("DEPTH_LIMIT")
            if isinstance(item,dict): stack.extend((v,level+1) for v in item.values())
            elif isinstance(item,list): stack.extend((v,level+1) for v in item)
        return obj
    except (ValueError,UnicodeError,RecursionError,TypeError): raise Rejected("INVALID_JSON") from None

class Producer:
    def __init__(self,kg_root,agents_root):
        kg=Path(kg_root).resolve(); ag=Path(agents_root).resolve()
        pins={"graph.py":"de5b7f79170f47f2ec0222c9ee3e9f0f98f846cf",
              "contracts/knowledge-graph.snapshot.v0.1.schema.json":"49b0a5692ea6857c9b619289713695a31ff5b0e6",
              "contracts/knowledge-graph.query-spec.v0.1.schema.json":"f24c52e3a31606ea89d25e8733423740a97c0512",
              "contracts/knowledge-graph.query-result.v0.1.schema.json":"28bab74784e90dc79cca12ea8b05046ab1e4422f",
              "fixtures/pins.json":"eb20f7d9c29e6a12a04d6622d5c8bb6207ed8d8f"}
        for path,expected in pins.items():
            if blob((kg/path).read_bytes())!=expected: raise Rejected("SOURCE_INTEGRITY")
        sys.path.insert(0,str(kg))
        import graph
        if Path(graph.__file__).resolve()!=kg/"graph.py": raise Rejected("SOURCE_INTEGRITY")
        self.graph=graph
        self.snapshot=graph.build(graph.pinned_sources())
        if self.snapshot["snapshot_sha256"]!=SNAPSHOT: raise Rejected("SOURCE_INTEGRITY")
        raw=(ag/"fixtures/records.json").read_bytes()
        if blob(raw)!="56f93ab9e4067e0d17184ef4fc3e256efb122d47": raise Rejected("SOURCE_INTEGRITY")
        self.records={}
        for item in strict(raw):
            key=item["artifact_id"]
            self.records[key]={"artifact_id":key,"contract_id":item["contract_id"],"schema_version":item["schema_version"],
                              "producer_status":item["status"],"artifact_sha256":hashlib.sha256(canonical(item)).hexdigest(),
                              "source_revision":AG_REV,"source_path":"candidate/mission10/fixtures/records.json",
                              "source_blob_sha":blob(raw),"classification":"SYNTHETIC_FIXTURE","validation_level":"L0","license":"NOASSERTION"}
        run_raw=(Path(__file__).parent/"fixtures/run-summary.json").read_bytes()
        if hashlib.sha256(run_raw).hexdigest()!=RUN_SUMMARY_SHA: raise Rejected("SOURCE_INTEGRITY")
        run=strict(run_raw)
        self.records[run["run_id"]]=run
        self.spec_schema=json.loads((kg/"contracts/knowledge-graph.query-spec.v0.1.schema.json").read_text())
        self.result_schema=json.loads((kg/"contracts/knowledge-graph.query-result.v0.1.schema.json").read_text())
    def metadata(self):
        s=self.snapshot
        return deepcopy({"snapshot_id":s["snapshot_id"],"snapshot_sha256":SNAPSHOT,"contract_id":s["contract_id"],"schema_version":s["schema_version"],
                         "node_count":len(s["nodes"]),"edge_count":len(s["edges"]),"source_refs":s["source_refs"],"governance":s["governance"]})
    def record(self,key):
        if not isinstance(key,str) or key not in self.records: raise Rejected("NOT_FOUND")
        return deepcopy(self.records[key])
    def query(self,spec,*,deadline=None,cancelled=lambda:False):
        deadline=time.monotonic()+2 if deadline is None else deadline
        def check():
            if cancelled(): raise Rejected("CANCELLED")
            if time.monotonic()>=deadline: raise Rejected("DEADLINE")
        check()
        if len(canonical(spec))>8192: raise Rejected("SIZE_LIMIT")
        if not isinstance(spec,dict): raise Rejected("INVALID_INPUT")
        try: self.graph.validate("query-spec",spec)
        except self.graph.GraphError: raise Rejected("INVALID_INPUT") from None
        if type(spec["max_depth"]) is not int or type(spec["max_results"]) is not int: raise Rejected("INVALID_INPUT")
        if "include_target" in spec and spec["operation"]!="learning_order": raise Rejected("INVALID_INPUT")
        if spec["snapshot_sha256"]!=SNAPSHOT: raise Rejected("SNAPSHOT_MISMATCH")
        result=self.graph.query(self.snapshot,spec)
        self.graph.validate("query-result",result)
        check()
        if len(canonical(result))>LIMIT: raise Rejected("SIZE_LIMIT")
        return result

RUN_SUMMARY_SHA="4f8fdb880332a9e34aef1521bd034fa13d18a8068ebdfaee7548c9f3b4da8fb8"
