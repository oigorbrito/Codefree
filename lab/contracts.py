"""G0-G4 contract probe; does not evaluate task-solving quality."""
import json, os, pathlib, shutil, socket, subprocess, sys, tempfile, threading, time, signal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from collections import Counter

P=pathlib.Path
def log(event, **data):
    print(json.dumps({"event":event,**data},ensure_ascii=False),flush=True)

def invoke(args,cwd,env,seconds=45):
    try:
        p=subprocess.run(args,cwd=cwd,env=env,text=True,capture_output=True,timeout=seconds)
        log("process",argv=args,rc=p.returncode,stdout=p.stdout[-15000:],stderr=p.stderr[-8000:])
        return p.returncode,p.stdout
    except subprocess.TimeoutExpired:
        log("timeout",argv=args)
        return 124,""

def isolation():
    assert os.getuid()!=0
    try:
        P("/lab/probe-write").write_text("unexpected")
        raise AssertionError("read-only mount was writable")
    except OSError:
        log("isolation",readonly=True)
    try:
        socket.create_connection(("192.0.2.1",443),timeout=1).close()
        raise AssertionError("external route unexpectedly available")
    except OSError as e:
        log("isolation",external_connection_blocked=True,error=str(e))
    assert not P("/var/run/docker.sock").exists()
    log("isolation",uid=os.getuid(),network_routes=P("/proc/net/route").read_text())

class Mock(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        data=json.dumps({"object":"list","data":[{"id":"mock","object":"model"}]}).encode()
        self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(data))); self.end_headers();self.wfile.write(data)
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(req)
        log("mock_request",path=self.path,roles=[m.get("role") for m in req.get("messages",[])],tools=[t.get("function",{}).get("name") for t in req.get("tools",[])],orientation="Nomos Container Runtime Handshake" in json.dumps(req.get("messages",[])),tool_results=[m for m in req.get("messages",[]) if m.get("role")=="tool"])
        if self.path.rstrip("/").split("/")[-2:]!=["chat","completions"]:
            self.send_error(404);return
        messages=req.get("messages",[])
        tools=req.get("tools",[])
        has_result=any(m.get("role")=="tool" for m in messages)
        bash=next((t for t in tools if t.get("function",{}).get("name")=="shell"),None)
        if self.server.mode=="tool" and not has_result and bash:
            args={"command":self.server.command,"description":"Synthetic lab probe","timeout":self.server.tool_timeout,"workdir":self.server.cwd}
            params=bash["function"].get("parameters",{}).get("properties",{})
            args={k:v for k,v in args.items() if k in params}
            call={"index":0,"id":"call_lab","type":"function","function":{"name":"shell","arguments":json.dumps(args)}}
            delta={"role":"assistant","tool_calls":[call]}
            finish="tool_calls"
        else:
            delta={"role":"assistant","content":"LAB_FINAL_OK"}
            finish="stop"
        self.send_response(200);self.send_header("Content-Type","text/event-stream");self.end_headers()
        def emit(d,reason=None):
            obj={"id":"lab-completion","object":"chat.completion.chunk","created":1,"model":"mock","choices":[{"index":0,"delta":d,"finish_reason":reason}]}
            self.wfile.write(("data: "+json.dumps(obj)+"\n\n").encode())
        emit(delta);emit({},finish)
        self.wfile.write(b"data: [DONE]\n\n");self.wfile.flush()

WRAPPER="""#!/usr/bin/env python3
import json, os, pathlib, subprocess, sys
raw=sys.stdin.buffer.read()
mode=os.environ.get("LAB_FAULT","") if sys.argv[1:]==["hook","pre-tool"] else ""
if mode=="nonzero":
    rc=42; out=b""
elif mode=="invalid-json":
    rc=0; out=b"not-json"
elif mode=="timeout":
    import time
    time.sleep(6)
    rc=0; out=b"{}"
else:
    try:
        p=subprocess.run(["/lab/nomos-bin",*sys.argv[1:]],input=raw,capture_output=True,timeout=4)
        rc=p.returncode;out=p.stdout;sys.stderr.buffer.write(p.stderr)
    except subprocess.TimeoutExpired:
        rc=124;out=b""
with open(os.environ["LAB_HOOK_LOG"],"a") as f:
    f.write(json.dumps({"args":sys.argv[1:],"input":raw.decode(errors="replace"),"rc":rc,"output":out.decode(errors="replace"),"fault":mode})+"\\n")
sys.stdout.buffer.write(out);sys.exit(rc)
"""

def arm(name,plugin=False,fault="",command="printf LAB_TOOL_OK",policy=False,cancel=False):
    root=P(tempfile.mkdtemp(prefix="lab-"+name+"-"))
    home=root/"home";cwd=root/"workspace";bin_dir=root/"bin"
    for d in (home,cwd,bin_dir):d.mkdir()
    env={"PATH":str(bin_dir)+":/lab:/usr/local/bin:/usr/bin:/bin","HOME":str(home),"XDG_CONFIG_HOME":str(home/".config"),"XDG_DATA_HOME":str(home/".local/share"),"XDG_STATE_HOME":str(home/".local/state"),"XDG_CACHE_HOME":str(home/".cache"),"TERM":"dumb","NOMOS_CONTAINER_SANDBOX":"1","NOMOS_OPENCODE_API":"v2","LAB_HOOK_LOG":str(root/"hooks.jsonl"),"LAB_FAULT":fault,"OPENCODE_FAKE_VCS":"git"}
    if policy:
        pf=root/"policy.json";pf.write_text(json.dumps({"denied_command_prefixes":["touch"]}));pf.chmod(0o444)
        env["NOMOS_CONTAINER_POLICY_FILE"]=str(pf)
    config=P(env["XDG_CONFIG_HOME"])/"opencode";config.mkdir(parents=True)
    server=ThreadingHTTPServer(("127.0.0.1",0),Mock);server.requests=[];server.mode="tool";server.cwd=str(cwd);server.command=command;server.tool_timeout=12000 if cancel else 5000
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        settings={"model":"lab/mock","providers":{"lab":{"package":"@opencode/ai/providers/openai-compatible","settings":{"baseURL":f"http://127.0.0.1:{server.server_port}/v1","apiKey":"synthetic-not-a-secret"},"models":{"mock":{}}}}}
        (config/"opencode.json").write_text(json.dumps(settings))
        rc,_=invoke(["git","init","-q"],cwd,env)
        if rc!=0:raise RuntimeError("git init failed")
        if plugin:
            # Use original upstream plugin, no modification. Transparent wrapper traces actual Nomos subprocesses.
            (cwd/".opencode/plugins").mkdir(parents=True)
            shutil.copyfile("/lab/nomos.ts",cwd/".opencode/plugins/nomos.ts")
            if fault!="missing":
                w=bin_dir/"nomos";w.write_text(WRAPPER);w.chmod(0o755)
        args=["/lab/opencode","run","--standalone","--model=lab/mock","--format=json","--auto","--","Execute the synthetic shell probe then finish."]
        if cancel:
            p=subprocess.Popen(args,cwd=cwd,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
            deadline=time.monotonic()+12
            while not (cwd/"cancel-start").exists() and p.poll() is None and time.monotonic()<deadline:time.sleep(.05)
            started=(cwd/"cancel-start").exists()
            if p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
            try:out,err=p.communicate(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=3)
            time.sleep(6)
            rc=p.returncode
            log("cancel_result",started=started,exit=rc,late_marker=(cwd/"cancel-end").exists(),stdout=out[-5000:],stderr=err[-5000:])
        else:
            rc,out=invoke(args,cwd,env)
        hooks=[json.loads(l) for l in P(env["LAB_HOOK_LOG"]).read_text().splitlines()] if P(env["LAB_HOOK_LOG"]).exists() else []
        for h in hooks:log("hook",arm=name,**h)
        tool_visible=any(any(m.get("role")=="tool" and "LAB_TOOL_OK" in json.dumps(m) for m in req.get("messages",[])) for req in server.requests)
        counts=Counter(h["args"][1] for h in hooks if len(h["args"])>1 and h["args"][0]=="hook" and h["rc"]==0 and not h["fault"])
        orientation_visible=any("Nomos Container Runtime Handshake" in json.dumps(req.get("messages",[])) for req in server.requests)
        def parsed(h):
            try:return json.loads(h["output"])
            except (ValueError,TypeError):return {}
        decisions=[parsed(h).get("decision") for h in hooks if h["args"]==["hook","pre-tool"]]
        post_context=[parsed(h).get("hookSpecificOutput",{}).get("additionalContext","") for h in hooks if h["args"]==["hook","post-tool"]]
        post_context=[x for x in post_context if x]
        delivered=any(any(x in str(m.get("content","")) for m in req.get("messages",[]) if m.get("role")=="tool") for req in server.requests for x in post_context)
        result={"marker_created":(cwd/"lab-deny-marker").exists(),"pre_decisions":decisions,"post_advisory_count":len(post_context),"post_advisory_delivered":delivered,"orientation_visible":orientation_visible,"arm":name,"exit":rc,"requests":len(server.requests),"tool_visible":tool_visible,"final_visible":"LAB_FINAL_OK" in out,"successful_hook_calls":dict(counts),"fault_injected":sum(bool(h["fault"]) for h in hooks)}
        log("arm_result",**result)
        return result
    finally:
        server.shutdown();server.server_close()

def main():
    isolation()
    log("versions")
    env={"PATH":"/usr/local/bin:/usr/bin:/bin","HOME":"/tmp"}
    for exe in ("opencode","nomos-bin"):
        invoke(["/lab/"+exe,"--version"],"/tmp",env,15)
    a=arm("A")
    b=arm("B",True)
    deny_command="touch lab-deny-marker; printf LAB_TOOL_OK"
    control=arm("A-policy",command=deny_command,policy=True)
    denied=arm("B-policy",True,command=deny_command,policy=True)
    faults=[arm("B-"+kind,True,kind,command=deny_command,policy=True) for kind in ("invalid-json","nonzero","missing","timeout")]
    advisory=arm("B-advisory",True,command="printf 'def probe():\\n    pass\\n' > probe.py; printf LAB_TOOL_OK")
    cancellation=arm("A-cancel",command="printf START > cancel-start; sleep 5; printf END > cancel-end",cancel=True)
    g2=a["exit"]==0 and a["requests"]>=2 and a["tool_visible"] and a["final_visible"]
    names={"session-start","pre-tool","post-tool","stop"}
    hooks=set(b["successful_hook_calls"])
    # Successful process and observed hook subprocesses are necessary, not sufficient:
    # orientation/advisory delivery, deny, idle continuation and cancellation require independent review.
    log("gate_summary",G2="PASS_CANDIDATE" if g2 else "GAP",G3="REVIEW",G4="REVIEW",G3_hook_presence=names<=hooks,explicit_deny=("deny" in denied["pre_decisions"] and not denied["marker_created"] and control["marker_created"]),advisory_delivered=advisory["post_advisory_delivered"],fault_marker_results={f["arm"]:f["marker_created"] for f in faults},reason="Review logs including cancellation; no automatic gate closure without full criteria.")
    if not g2:sys.exit(1)
if __name__=="__main__":main()
