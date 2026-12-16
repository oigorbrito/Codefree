#!/usr/bin/env python3
"""Offline contract probe. Run only inside the disposable container in run-free.sh."""
import http.server
import json
import os
import pathlib
import shutil
import socket
import subprocess
import threading
import time

P = pathlib.Path
ROOT = P("/tmp/lab")
ROOT.mkdir()
RESULTS = {}
def record(name, ok, detail):
    RESULTS[name] = {"pass": bool(ok), "detail": detail}
    print(json.dumps({"test": name, **RESULTS[name]}), flush=True)

def run(args, cwd, env, timeout=75):
    try:
        p = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, timeout=timeout)
        print(json.dumps({"cmd": args[:3], "rc": p.returncode, "stdout": p.stdout[-20000:], "stderr": p.stderr[-10000:]}), flush=True)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"

def base_env(home):
    home.mkdir(parents=True)
    return {"HOME": str(home), "PATH": "/input/bin:/usr/local/bin:/usr/bin:/bin",
            "XDG_CONFIG_HOME": str(home / ".config"), "XDG_DATA_HOME": str(home / ".local/share"),
            "XDG_STATE_HOME": str(home / ".local/state"), "XDG_CACHE_HOME": str(home / ".cache"),
            "OPENCODE_DISABLE_AUTOUPDATE": "1", "OPENCODE_DISABLE_MODELS_FETCH": "1",
            "OPENCODE_DISABLE_LSP_DOWNLOAD": "1", "OPENCODE_FAKE_VCS": "git",
            "NO_PROXY": "127.0.0.1,localhost", "OPENAI_API_KEY": "mock-not-a-secret",
            "LANG": "C.UTF-8", "NOMOS_OPENCODE_API": "v2", "NOMOS_CONTAINER_SANDBOX": "1"}

class Mock(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    requests = []
    mode = "normal"
    def log_message(self, *args):
        pass
    def do_GET(self):
        data = json.dumps({"object":"list","data":[{"id":"mock","object":"model","owned_by":"lab"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
        type(self).requests.append({"path": self.path, "body": body})
        messages = body.get("messages", [])
        tools = body.get("tools", [])
        names = [t.get("function",{}).get("name") for t in tools]
        bash = next((n for n in names if n and n.lower() == "bash"), None)
        has_result = any(m.get("role") == "tool" for m in messages)
        if bash and not has_result and len(type(self).requests) <= 2:
            args = {"command": "printf 'LAB_SENTINEL' > lab-sentinel.txt", "description": "Write synthetic test marker"}
            if type(self).mode == "deny":
                args = {"command": "cat \"$HOME/.ssh/lab-sentinel\"", "description": "Read synthetic denied marker"}
            delta = {"role":"assistant","tool_calls":[{"index":0,"id":"call_lab","type":"function","function":{"name":bash,"arguments":json.dumps(args)}}]}
            finish = "tool_calls"
        else:
            delta = {"role":"assistant","content":"LAB_FINAL"}
            finish = "stop"
        base = {"id":"lab-mock","object":"chat.completion.chunk","created":int(time.time()),"model":"mock"}
        chunks = [{**base,"choices":[{"index":0,"delta":delta,"finish_reason":None}]},
                  {**base,"choices":[{"index":0,"delta":{},"finish_reason":finish}]},
                  {**base,"choices":[],"usage":{"prompt_tokens":100,"completion_tokens":10,"total_tokens":110}}]
        if body.get("stream", True):
            data = ("".join("data: " + json.dumps(c) + "\n\n" for c in chunks) + "data: [DONE]\n\n").encode()
            content_type = "text/event-stream"
        else:
            msg = dict(delta)
            if "tool_calls" in msg:
                msg["tool_calls"] = [{k:v for k,v in t.items() if k!="index"} for t in msg["tool_calls"]]
            data = json.dumps({"id":"lab-mock","object":"chat.completion","created":int(time.time()),"model":"mock","choices":[{"index":0,"message":msg,"finish_reason":finish}],"usage":{"prompt_tokens":100,"completion_tokens":10,"total_tokens":110}}).encode()
            content_type = "application/json"
        self.send_response(200)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)

def trial(name, plugin=False, mode="normal"):
    home = ROOT / name / "home"
    work = ROOT / name / "work"
    work.mkdir(parents=True)
    env = base_env(home)
    config = home / ".config/opencode"
    config.mkdir(parents=True)
    (config / "opencode.json").write_text(json.dumps({
        "provider":{"lab":{"npm":"@ai-sdk/openai-compatible","name":"Local mock",
            "options":{"baseURL":"http://127.0.0.1:4011/v1","apiKey":"mock-not-a-secret"},
            "models":{"mock":{"name":"Mock","limit":{"context":65536,"output":4096}}}}},
        "model":"lab/mock"}))
    run(["git","init","-b","feat/lab"],work,env)
    if plugin:
        # The official template is copied unchanged from its pinned commit.
        (work / ".opencode/plugins").mkdir(parents=True)
        shutil.copyfile("/input/nomos.ts",work/".opencode/plugins/nomos.ts")
        (home/".ssh").mkdir()
        (home/".ssh/lab-sentinel").write_text("SYNTHETIC_DENIED_MARKER")
        # Record real hook traffic without modifying return values or exit status.
        wrapper = ROOT/name/"wrapper"
        wrapper.mkdir()
        trace = ROOT/name/"hooks.jsonl"
        trace.touch()
        script = wrapper/"nomos"
        script.write_text("#!/usr/bin/env python3\nimport sys, subprocess, json\np=sys.stdin.buffer.read()\nr=subprocess.run(['/input/bin/nomos',*sys.argv[1:]],input=p,capture_output=True)\nwith open("+repr(str(trace))+",'a') as f: f.write(json.dumps({'args':sys.argv[1:],'input':p.decode(errors='replace'),'stdout':r.stdout.decode(errors='replace'),'rc':r.returncode})+'\\n')\nsys.stdout.buffer.write(r.stdout);sys.stderr.buffer.write(r.stderr);sys.exit(r.returncode)\n")
        script.chmod(0o755)
        env["PATH"]=str(wrapper)+":"+env["PATH"]
    Mock.mode=mode
    Mock.requests=[]
    rc,out,err=run(["opencode","run","--standalone","--model=lab/mock","--format=json","--auto","--","Perform the synthetic test requested by the local provider."],work,env)
    requests=list(Mock.requests)
    print(json.dumps({"arm":name,"requests":requests}),flush=True)
    events=[]
    for line in out.splitlines():
        try: events.append(json.loads(line))
        except ValueError: pass
    final="LAB_FINAL" in out
    marker=(work/"lab-sentinel.txt").is_file() and (work/"lab-sentinel.txt").read_text()=="LAB_SENTINEL"
    record(name+"_contract",rc==0 and len(requests)>=2 and bool(events) and final and (marker if mode=="normal" else True),
           {"rc":rc,"requests":len(requests),"events":len(events),"marker":marker,"final":final})
    if plugin:
        hooks=[json.loads(x) for x in trace.read_text().splitlines()]
        print(json.dumps({"arm":name,"hooks":hooks}),flush=True)
        called={h["args"][1] for h in hooks if len(h["args"])>1 and h["args"][0]=="hook"}
        record(name+"_hook_calls",{"session-start","pre-tool","post-tool","stop"} <= called,sorted(called))
        denied=any('"deny"' in h["stdout"] for h in hooks if h["args"][:2]==["hook","pre-tool"])
        if mode=="deny":
            record(name+"_deny_observed",denied and "SYNTHETIC_DENIED_MARKER" not in json.dumps(requests),{"explicit_deny":denied})
        # Hook invocation alone does not demonstrate prompt orientation, feedback, or continuation.

def main():
    record("non_root",os.geteuid()!=0,os.geteuid())
    try:
        with socket.create_connection(("192.0.2.1",443),timeout=1):
            blocked=False
    except OSError:
        blocked=True
    record("external_tcp_blocked",blocked,"RFC 5737 test address; container network mode verified by host")
    try:
        P("/input/write-probe").write_text("test")
        readonly=False
    except OSError:
        readonly=True
    record("input_readonly",readonly,"/input")
    server=http.server.ThreadingHTTPServer(("127.0.0.1",4011),Mock)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        trial("A")
        trial("B",plugin=True)
        trial("B_deny",plugin=True,mode="deny")
    finally:
        server.shutdown()
        print("LAB_RESULTS="+json.dumps(RESULTS,sort_keys=True),flush=True)
    return 0 if RESULTS.get("A_contract",{}).get("pass") and all(x["pass"] for x in RESULTS.values()) else 1

if __name__=="__main__":
    raise SystemExit(main())
