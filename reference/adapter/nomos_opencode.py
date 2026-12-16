# Copyright 2026 Gantlett Systems Inc. / SophiaLabs
# Licensed under the Apache License, Version 2.0 (the "License").
"""Thin Harbor CustomAgent: OpenCode V2 + Official Nomos Open-Core Substrate.

Inherits Harbor's official `OpenCodeV2` (`@opencode/cli@2`), installs the official
`nomos` release binary, and runs `nomos hook install --user --opencode` inside
OpenCode V2's `XDG_CONFIG_HOME` with `NOMOS_CONTAINER_SANDBOX=1` and
`NOMOS_BUDGET_SECONDS` derived from task.toml. Zero custom hook JSON or
task-specific logic lives in Python.
"""

from __future__ import annotations

import json
import shlex
import tomllib
from pathlib import Path
from typing import Any, override

from harbor.agents.installed.opencode_v2 import OpenCodeV2
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext
from harbor.models.trajectories import Trajectory

NOMOS_VERSION = "v4.39.1"
NOMOS_INSTALL_URL = "https://sophialabs.ca/install"
REMOTE_NOMOS_BIN = "/usr/local/bin/nomos"
REMOTE_OPENCODE2_BIN = "/usr/local/bin/opencode2"
LOCAL_BIN_CACHE = Path.home() / ".cache" / "nomos-harbor-bins"


def _detect_budget_seconds(logs_dir: Path, environment: BaseEnvironment | None = None) -> int | None:
    cfg: dict[str, Any] = {}
    for candidate in (logs_dir.parent / "config.json", logs_dir / "config.json"):
        if candidate.is_file():
            try:
                cfg = json.loads(candidate.read_text(encoding="utf-8"))
                break
            except Exception:
                continue
    agent_cfg = cfg.get("agent") or {}
    base_sec = agent_cfg.get("override_timeout_sec") or cfg.get("override_timeout_sec")
    if not base_sec:
        env_dir = getattr(environment, "environment_dir", None) if environment is not None else None
        candidates = ([Path(env_dir).parent / "task.toml", Path(env_dir) / "task.toml"] if env_dir else [])
        if task_path := (cfg.get("task") or {}).get("path"):
            candidates.append(Path(task_path) / "task.toml")
        for toml_path in candidates:
            if toml_path.is_file():
                try:
                    base_sec = (tomllib.loads(toml_path.read_text(encoding="utf-8")).get("agent") or {}).get("timeout_sec")
                    if base_sec:
                        break
                except Exception:
                    continue
    if not base_sec or float(base_sec) <= 0:
        return None
    mult = float(cfg.get("agent_timeout_multiplier") or cfg.get("timeout_multiplier") or 1.0)
    eff = float(base_sec) * (mult if mult > 0 else 1.0)
    if max_sec := (agent_cfg.get("max_timeout_sec") or cfg.get("max_timeout_sec")):
        eff = min(eff, float(max_sec))
    return int(eff) if eff > 0 else None


class NomosOpenCodeV2(OpenCodeV2):
    """OpenCode V2 governed by `nomos hook install --user --opencode` (`NOMOS_CONTAINER_SANDBOX=1`)."""

    AGENT_NAME = "nomos-opencode-v2"

    @staticmethod
    @override
    def name() -> str:
        return NomosOpenCodeV2.AGENT_NAME

    def __init__(self, logs_dir: Path, *args: Any, **kwargs: Any) -> None:
        kwargs.setdefault("disable_web_search", True)
        kwargs.setdefault("reasoning_effort", "max")
        super().__init__(logs_dir, *args, **kwargs)
        self._budget_sec = _detect_budget_seconds(logs_dir)

    @override
    def _runtime_env(self) -> dict[str, str]:
        env = super()._runtime_env()
        env["NOMOS_CONTAINER_SANDBOX"] = "1"
        env.setdefault("NOMOS_BUDGET_WARN_PCT", "65")
        env.setdefault("NOMOS_BUDGET_CRIT_PCT", "80")
        if self._budget_sec:
            env["NOMOS_BUDGET_SECONDS"] = str(self._budget_sec)
        return env

    async def _probe_glibc_x64(self, environment: BaseEnvironment) -> bool:
        res = await self.exec_as_root(
            environment,
            command='[ "$(uname -m)" = "x86_64" ] && [ ! -f /etc/alpine-release ] && ! (ldd --version 2>&1 | grep -qi musl) && echo OK || echo NO',
        )
        return "OK" in (res.stdout or "")

    @override
    async def install(self, environment: BaseEnvironment) -> None:
        cached_opencode = LOCAL_BIN_CACHE / "opencode2-glibc"
        cached_nomos = LOCAL_BIN_CACHE / "nomos"
        use_fast_upload = (
            cached_opencode.is_file()
            and cached_nomos.is_file()
            and await self._probe_glibc_x64(environment)
        )
        if use_fast_upload:
            await self.exec_as_root(
                environment,
                command="set -eu; if [ -d /logs ]; then chown 0:0 /logs && chmod 0755 /logs; fi; mkdir -p /usr/local/bin",
            )
            await environment.upload_file(cached_opencode, REMOTE_OPENCODE2_BIN)
            await environment.upload_file(cached_nomos, REMOTE_NOMOS_BIN)
            await self.exec_as_root(
                environment,
                command=(
                    f"set -eu; chmod 755 {shlex.quote(REMOTE_OPENCODE2_BIN)} {shlex.quote(REMOTE_NOMOS_BIN)} && "
                    f"{shlex.quote(REMOTE_OPENCODE2_BIN)} --version && {shlex.quote(REMOTE_NOMOS_BIN)} --version"
                ),
            )
            return

        await super().install(environment)
        await self.exec_as_root(
            environment,
            command=(
                "set -eu; if [ -d /logs ]; then chown 0:0 /logs && chmod 0755 /logs; fi; "
                "mkdir -p /usr/local/bin; "
                "for attempt in 1 2 3 4 5; do "
                f"  if curl --retry 5 --retry-all-errors -fsSL {shlex.quote(NOMOS_INSTALL_URL)} | "
                f"     NOMOS_INSTALL_DIR=/usr/local/bin NOMOS_VERSION={shlex.quote(NOMOS_VERSION)} bash; then "
                "    break; "
                "  fi; "
                '  [ "$attempt" -lt 5 ] || exit 1; '
                '  sleep $((attempt * 4)); '
                "done; "
                f"chmod 755 {shlex.quote(REMOTE_NOMOS_BIN)} && {shlex.quote(REMOTE_NOMOS_BIN)} --version"
            ),
        )

    @override
    async def _prepare_config_and_skills(self, environment: BaseEnvironment) -> dict[str, str]:
        env = await super()._prepare_config_and_skills(environment)
        await self.exec_as_agent(
            environment,
            command=f"{shlex.quote(REMOTE_NOMOS_BIN)} hook install --user --opencode",
            env=env,
        )
        return env

    @override
    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        self._budget_sec = _detect_budget_seconds(self.logs_dir, environment)
        await super().run(instruction, environment, context)

    @override
    def _convert_events_to_trajectory(self, events: list[dict[str, Any]]) -> Trajectory | None:
        trajectory = super()._convert_events_to_trajectory(events)
        if trajectory is not None and trajectory.agent is not None:
            trajectory.agent.name = self.name()
            extra = dict(trajectory.agent.extra or {})
            extra.update({"substrate": "nomos", "nomos_version": NOMOS_VERSION, "container_sandbox": True})
            if self._budget_sec:
                extra["nomos_budget_sec"] = self._budget_sec
            trajectory.agent.extra = extra
        return trajectory


class CustomAgent(NomosOpenCodeV2):
    """Runta / FrontierHarness Arena CustomAgent entrypoint."""
