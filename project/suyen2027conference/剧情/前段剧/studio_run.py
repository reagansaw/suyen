#!/usr/bin/env python3
"""只在 Reagan 讲了要跑才用。用法：studio_run.py schema-credits | dry <ids> | run <ids> | status"""
import json,sys,io,contextlib,importlib.util
argv=sys.argv[1:]; sys.argv=["x","--check"]
spec=importlib.util.spec_from_file_location("b","build_canvas.py"); b=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    try: spec.loader.exec_module(b)
    except SystemExit: pass
if argv[0]=="schema-credits":
    r=b.call("get_schema"); print(json.dumps(r["credit_examples"],ensure_ascii=False)[:3000]); print(json.dumps(r["happywan"],ensure_ascii=False)[:2500])
elif argv[0]=="dry": print(json.dumps(b.call("run_nodes",workflow_id=b.WID,node_ids=argv[1:],dry_run=True),ensure_ascii=False,indent=1)[:5000])
elif argv[0]=="run": print(json.dumps(b.call("run_nodes",workflow_id=b.WID,node_ids=argv[1:]),ensure_ascii=False,indent=1)[:3000])
elif argv[0]=="status": print(json.dumps(b.call("run_status",workflow_id=b.WID),ensure_ascii=False,indent=1)[:5000])
