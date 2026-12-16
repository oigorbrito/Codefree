"""Regression of the observed Latitude delivery failure, not a model benchmark.

The actual original Arena adapter is used, with Harbor 0.27.0 candidate,
pinned CLI binaries, original Latitude task and original tests. A deterministic
HTTP model fixture supplies an edit; it never executes the edit itself.
No real provider, API credentials, or model usage.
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

async def main(harbor_source, runtime, latitude):
    root = Path(tempfile.mkdtemp(prefix="arena-latitude-regression-"))
    task = root / "task"
    fixture = harbor_source / "tests/runtime/agents/fixtures/opencode-v2"
    shutil.copytree(fixture, task)
    env_dir = task / "environment"
    shutil.copytree(latitude / "workspace", env_dir / "workspace")
    shutil.copy2(latitude / "prompt.md", task / "instruction.md")
    # Substitute only the synthetic provider's scripted instruction selector and edit.
    provider = env_dir / "provider.py"
    original = provider.read_text()
    assert all(s in original for s in ("BUILD_FIXTURE", "/workspace/answer.txt", "needs a fix", "fixed by target"))
    provider.write_text(original.replace("BUILD_FIXTURE", "mergeIntervals loses coverage")
                        .replace("/workspace/answer.txt", "/workspace/src/intervals.js")
                        .replace("needs a fix", "last[1] = end")
                        .replace("fixed by target", "last[1] = Math.max(last[1], end)"))
    # Preserve the original three task files and git baseline, matching the failed local run.
    (env_dir / "Dockerfile").write_text("""FROM node:22-bookworm@sha256:a9d1a8d55c021ed343f07bf360b214da01a663c00e1ea1ab925e64b296611a31 AS node
FROM python@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
COPY --from=node /usr/local/bin/node /usr/local/bin/node
WORKDIR /workspace
COPY workspace/ /workspace/
RUN node --version && git --version && git init -q && git add . && git -c user.name=Benchmark -c user.email=benchmark@localhost -c commit.gpgsign=false commit -qm baseline
RUN if node --test --test-reporter=spec; then echo 'Unexpected baseline pass'; exit 1; fi
COPY provider.py entrypoint.sh /fixture/
ENTRYPOINT ["sh", "/fixture/entrypoint.sh"]
""")
    for name in ("intervals.test.js", "package.json"):
        shutil.copy2(latitude / "workspace" / name, task / "tests" / name)
    (task / "tests" / "test.sh").write_text("""#!/bin/bash
set -euo pipefail
cd /workspace
cmp /tests/intervals.test.js intervals.test.js
cmp /tests/package.json package.json
test ! -e worktrees
test "$(git diff --name-only)" = src/intervals.js
# Verify the original suite in the original delivery directory, not a worktree.
cp /tests/intervals.test.js intervals.test.js
node --test --test-reporter=spec
printf '1.0\\n' > /logs/verifier/reward.txt
""")
    (task / "task.toml").write_text('schema_version = "1.4"\nartifacts = [{ source = "/workspace/src/intervals.js", destination = "intervals.js" }]\n[agent]\ntimeout_sec = 120\n[environment]\ncpus = 2\nmemory_mb = 2048\nnetwork_mode = "no-network"\n[verifier]\ntimeout_sec = 30\n')
    LOCAL_BIN_CACHE.mkdir(parents=True, exist_ok=True)
    shutil.copy2(runtime / "opencode", LOCAL_BIN_CACHE / "opencode2-glibc")
    shutil.copy2(runtime / "nomos", LOCAL_BIN_CACHE / "nomos")
    native = {
        "default_agent": "build", "snapshots": False, "warming": False, "update": "disable",
        "permissions": [{"action": "*", "resource": "*", "effect": "allow"}],
        "agents": {"build": {"permissions": [{"action": "*", "resource": "*", "effect": "allow"}]}},
        "title": {"model": "openai/fixture-title"},
        "policies": [{"action": "provider.use", "resource": "*", "effect": "deny"},
                     {"action": "provider.use", "resource": "openai", "effect": "allow"},
                     {"action": "tool.use", "resource": "*", "effect": "allow"}],
        "providers": {"openai": {"settings": {"apiKey": "{env:FIXTURE_TARGET_API_KEY}"},
                                 "models": {"fixture-target": {"name": "fixture-target", "variants": [{"id": "max", "settings": {}}]},
                                            "fixture-title": {"name": "fixture-title"}}}}
    }
    config = TrialConfig(
        task=TaskConfig(path=task),
        trial_name=f"codefree-latitude-regression-{uuid.uuid4().hex[:12]}",
        trials_dir=root / "trials",
        agent=AgentConfig(import_path="nomos_opencode:CustomAgent", model_name="openai/fixture-target",
                          model_api_format="openai_chat_completions", base_url="http://127.0.0.1:8000/v1",
                          env={"FIXTURE_TARGET_API_KEY": "synthetic-target-key"}, override_setup_timeout_sec=120,
                          kwargs={"version": "2.4.3", "opencode_config": native}),
        environment=EnvironmentConfig(type=EnvironmentType.DOCKER, delete=True),
    )
    async with asyncio.timeout(480):
        trial = await Trial.create(config)
        result = await trial.run()
    print("TRIAL_EXCEPTION", result.exception_info)
    print("TRIAL_REWARD", result.verifier_result.rewards if result.verifier_result else None)
    for filename in ("opencode-v2.txt", "fake-provider.jsonl", "trajectory.json"):
        path = trial.paths.agent_dir / filename
        if path.is_file():
            print("SYNTHETIC_LOG", filename, path.read_text()[-18000:])
    assert result.exception_info is None, result.exception_info
    assert result.verifier_result.rewards == {"reward": 1.0}
    trajectory = json.loads((trial.paths.agent_dir / "trajectory.json").read_text())
    assert trajectory["agent"]["name"] == "nomos-opencode-v2"
    assert trajectory["agent"]["extra"]["container_sandbox"] is True
    assert trajectory["agent"]["extra"]["nomos_version"] == "v4.39.1"
    assert "last[1] = Math.max(last[1], end)" in (trial.paths.artifacts_dir / "intervals.js").read_text()
    records = [json.loads(x) for x in (trial.paths.agent_dir / "fake-provider.jsonl").read_text().splitlines()]
    assert not any(x.get("kind") in ("fetch", "error") for x in records)
    assert any(x.get("tool") == "edit" for x in records)
    print("LATITUDE_ORIGINAL_ADAPTER_DELIVERY_PASS", json.dumps({"reward": 1, "model": "synthetic", "agent": trajectory["agent"], "requests": len(records)}))

if __name__ == "__main__":
    asyncio.run(main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])))
