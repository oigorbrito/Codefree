"""Contract check of recovered adapter against explicitly identified Harbor candidate.
No LLM, external task or actual Harbor job execution.
"""
import asyncio
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import AsyncMock

from harbor.agents.installed.opencode_v2 import OpenCodeV2
from nomos_opencode import CustomAgent

def main(out):
    root=Path(tempfile.mkdtemp(prefix="codefree-adapter-"))
    logs=root/"agent"
    logs.mkdir()
    (root/"config.json").write_text(json.dumps({"agent":{"override_timeout_sec":120,"max_timeout_sec":150},"agent_timeout_multiplier":2}))
    agent=CustomAgent(logs_dir=logs,model_name="openai/test-model",version="2.4.3")
    assert isinstance(agent,OpenCodeV2)
    assert agent.name()=="nomos-opencode-v2"
    assert agent.options.reasoning_effort=="max"
    assert agent.options.disable_web_search
    assert agent._budget_sec==150
    agent.exec_as_agent=AsyncMock()
    env=asyncio.run(agent._prepare_config_and_skills(None))
    calls=agent.exec_as_agent.await_args_list
    assert calls[-1].kwargs["command"]=="/usr/local/bin/nomos hook install --user --opencode"
    assert all(env[k]==v for k,v in {"NOMOS_CONTAINER_SANDBOX":"1","NOMOS_BUDGET_SECONDS":"150","NOMOS_BUDGET_WARN_PCT":"65","NOMOS_BUDGET_CRIT_PCT":"80"}.items())
    config=agent._native_config()
    assert all({"action":"tool.use","resource":f"{tool}:*","effect":"deny"} in config["policies"] for tool in ("websearch","webfetch"))
    print("ORIGINAL_ADAPTER_CONFIG_CONTRACT_OK",json.dumps({"budget":agent._budget_sec,"variant":agent.options.reasoning_effort,"policies":config["policies"],"install":calls[-1].kwargs["command"]}))
    # Only hand off known non-secret env values to the separate offline installer test.
    keys=("NOMOS_CONTAINER_SANDBOX","NOMOS_BUDGET_SECONDS","NOMOS_BUDGET_WARN_PCT","NOMOS_BUDGET_CRIT_PCT","XDG_CONFIG_HOME","XDG_DATA_HOME","XDG_STATE_HOME","OPENCODE_FAKE_VCS")
    selected={k:env[k] for k in keys if k in env}
    for k in ("XDG_CONFIG_HOME","XDG_DATA_HOME","XDG_STATE_HOME"):
        assert selected[k].startswith("/logs/"),selected[k]
    out.write_text(json.dumps({"env":selected,"config":config,"command":calls[-1].kwargs["command"]}))
if __name__=="__main__":
    main(Path(sys.argv[1]))
