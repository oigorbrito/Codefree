#!/usr/bin/env python3
"""Read public job configuration using the Arena's published page-payload method.
Do not download trials, prompts, evaluator files, or credentials.
"""
import json
import re
import urllib.request
import urllib.parse

JOBS = {
    "glm-5.3-flash":"3f06f645-b652-44b0-b011-925f7528ad3a",
    "deepseek":"cf22353b-655f-49ff-881f-4a21b15a1638",
    "glm-5.3":"a20ece3c-93f0-4368-a971-d466cc743dab",
    "muse":"6d522989-7c2a-42ca-9dc7-7717039bd41d",
    "kimi":"6da37374-640b-415a-b789-d1fcebae701a",
}
HOST = "https://hub.harborframework.com"
def payload(url):
    req = urllib.request.Request(url,headers={"User-Agent":"CODEFREE-reference-recovery/1.0"})
    with urllib.request.urlopen(req,timeout=30) as resp:
        html=resp.read(12*1024*1024).decode("utf-8")
    return "".join(json.loads(m.group(1)) for m in re.finditer(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)',html))

def select(obj,keys):
    return {k:obj[k] for k in keys if k in obj and isinstance(obj[k],(str,int,float,bool,type(None)))}

def get_config(job):
    p=payload(HOST+"/jobs/"+job)
    m=re.search(r'NEXT_REDIRECT;[a-z]+;(/orgs/[^;]+/jobs/[0-9a-f-]{36});',p)
    if not m:
        raise ValueError("public org redirect missing")
    base=urllib.parse.urljoin(HOST,m.group(1))
    if urllib.parse.urlparse(base).netloc!=urllib.parse.urlparse(HOST).netloc:
        raise ValueError("unexpected host")
    p=payload(base+"/configuration")
    for m in re.finditer(r':T[0-9a-f]+,(?=\{\n)',p):
        try: cfg,_=json.JSONDecoder().raw_decode(p[m.end():])
        except ValueError: continue
        if isinstance(cfg,dict) and "datasets" in cfg and "n_attempts" in cfg:
            return cfg
    raise ValueError("public job configuration missing")

for model,job in JOBS.items():
    try:
        cfg=get_config(job)
        result=select(cfg,["harbor_version","harbor_git_commit","harbor_commit","version","n_attempts","agent_timeout_multiplier","verifier_timeout_multiplier","timeout_multiplier","n_concurrent_trials","max_timeout_sec","override_timeout_sec"])
        agents=cfg.get("agents") or [cfg.get("agent") or {}]
        result["agents"]=[]
        for a in agents:
            safe=select(a,["name","import_path","model_name","version","override_timeout_sec","max_timeout_sec"])
            safe["kwargs"]=select(a.get("kwargs") or {},["version","reasoning_effort","variant","disable_web_search","model_api_format","model_api_key_name","skip_model_parsing"])
            result["agents"].append(safe)
        result["datasets"]=[select(x,["name","version","registry_name","dataset_name","dataset_version","ref"]) for x in cfg.get("datasets",[]) if isinstance(x,dict)]
        result["environment"]=select(cfg.get("environment") or {},["type","environment_type","override_cpus","override_memory_mb","override_storage_mb","allow_internet","is_network_enabled"])
        print("PUBLIC_JOB_CONFIG",json.dumps({"model":model,"job":job,"config":result},sort_keys=True))
    except Exception as e:
        print("PUBLIC_JOB_CONFIG_UNKNOWN",json.dumps({"model":model,"job":job,"error":type(e).__name__}))
