"""One synthetic end-to-end Harbor trial using the original Arena adapter.
Purpose: validate the new adapter wiring (not benchmark capability).
Harbor revision is a compatible candidate, not proven historical.
"""
import asyncio
import json
import shutil
from pathlib import Path
import sys
import tempfile
import uuid
from harbor.models.environment_type import EnvironmentType
from harbor.models.trial.config import AgentConfig, EnvironmentConfig, TaskConfig, TrialConfig
from harbor.trial.trial import Trial
from nomos_opencode import LOCAL_BIN_CACHE

async def main(harbor_source, runtime):
    root=Path(tempfile.mkdtemp(prefix="arena-reference-e2e-"))
    task=root/"task"
    fixture=harbor_source/"tests/runtime/agents/fixtures/opencode-v2"
    shutil.copytree(fixture,task)
    # Use glibc so the original adapter uploads exact cached binaries, avoiding its network installer fallback.
    dockerfile=task/"environment/Dockerfile"
    dockerfile.write_text('FROM python@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64\nWORKDIR /workspace\nRUN printf "needs a fix\\n" > answer.txt\nCOPY opencode.json /workspace/opencode.json\nCOPY provider.py entrypoint.sh /fixture/\nENTRYPOINT ["sh", "/fixture/entrypoint.sh"]\n')
    (task/"instruction.md").write_text("BUILD_FIXTURE: replace needs a fix with fixed by target in /workspace/answer.txt using the native tool.\n")
    (task/"task.toml").write_text('schema_version = "1.4"\nartifacts = [{ source = "/workspace/answer.txt", destination = "answer.txt" }]\n[agent]\ntimeout_sec = 120\n[environment]\ncpus = 2\nmemory_mb = 2048\nnetwork_mode = "no-network"\n[verifier]\ntimeout_sec = 30\n')
    LOCAL_BIN_CACHE.mkdir(parents=True,exist_ok=True)
    shutil.copy2(runtime/"opencode",LOCAL_BIN_CACHE/"opencode2-glibc")
    shutil.copy2(runtime/"nomos",LOCAL_BIN_CACHE/"nomos")
    # Synthetic credential and endpoint; no real provider. Model variant max is explicitly supported by the fixture.
    native={
        "default_agent":"build","snapshots":False,"warming":False,"update":"disable",
        "permissions":[{"action":"*","resource":"*","effect":"allow"}],
        "agents":{"build":{"permissions":[{"action":"*","resource":"*","effect":"allow"}]},"title":{"model":"openai/fixture-title"}},
        "policies":[{"action":"provider.use","resource":"*","effect":"deny"},{"action":"provider.use","resource":"openai","effect":"allow"},{"action":"tool.use","resource":"*","effect":"allow"}],
        "providers":{"openai":{"settings":{"apiKey":"{env:FIXTURE_TARGET_API_KEY}"},"models":{"fixture-target":{"name":"fixture-target","variants":[{"id":"max","settings":{}}]},"fixture-title":{"name":"fixture-title"}}}}
    }
    config=TrialConfig(
        task=TaskConfig(path=task),
        trial_name=f"codefree-reference-{uuid.uuid4().hex[:12]}",
        trials_dir=root/"trials",
        agent=AgentConfig(import_path="nomos_opencode:CustomAgent",model_name="openai/fixture-target",model_api_format="openai_chat_completions",base_url="http://127.0.0.1:8000/v1",env={"FIXTURE_TARGET_API_KEY":"synthetic-target-key"},override_setup_timeout_sec=120,kwargs={"version":"2.4.3","opencode_config":native}),
        environment=EnvironmentConfig(type=EnvironmentType.DOCKER,delete=True)
    )
    async with asyncio.timeout(480):
        trial=await Trial.create(config)
        result=await trial.run()
    print("TRIAL_EXCEPTION",result.exception_info)
    print("TRIAL_REWARD",result.verifier_result.rewards if result.verifier_result else None)
    for filename in ("opencode-v2.txt","fake-provider.jsonl","trajectory.json"):
        path=trial.paths.agent_dir/filename
        if path.is_file(): print("SYNTHETIC_LOG",filename,path.read_text()[-18000:])
    assert result.exception_info is None,result.exception_info
    assert result.verifier_result.rewards=={"reward":1.0}
    trajectory=json.loads((trial.paths.agent_dir/"trajectory.json").read_text())
    assert trajectory["agent"]["name"]=="nomos-opencode-v2"
    assert trajectory["agent"]["extra"]["nomos_version"]=="v4.39.1"
    assert trajectory["agent"]["extra"]["nomos_budget_sec"]==120
    assert (trial.paths.artifacts_dir/"answer.txt").read_text()=="fixed by target\n"
    records=[json.loads(x) for x in (trial.paths.agent_dir/"fake-provider.jsonl").read_text().splitlines()]
    assert not any(x.get("kind") in ("fetch","error") for x in records)
    print("ORIGINAL_ADAPTER_HARBOR_TRIAL_OK",json.dumps({"reward":1,"model":"synthetic","agent":trajectory["agent"],"requests":len(records)}))

if __name__=="__main__":
    asyncio.run(main(Path(sys.argv[1]),Path(sys.argv[2])))
