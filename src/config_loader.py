from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml


CONFIG_DIR = Path(__file__).parent.parent / "config"


def load_yaml(filename: str) -> dict:
    path = CONFIG_DIR / filename
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_config() -> dict:
    return load_yaml("config.yaml")


def load_prompts() -> dict:
    return load_yaml("prompts.yaml")


def load_tools() -> dict:
    return load_yaml("tools.yaml")


def get_system_prompt() -> str:
    prompts = load_prompts()
    return prompts.get("system_prompt", "").strip()


def get_tools_schema() -> list[dict]:
    tools = load_tools()
    return tools.get("tools", [])


def get_llm_config() -> dict:
    config = load_config()
    return config.get("llm", {})


def get_api_key() -> str:
    llm_config = get_llm_config()
    env_var = llm_config.get("api_key_env", "MINIMAX_API_KEY")
    api_key = os.getenv(env_var)
    if not api_key:
        raise ValueError(f"请设置环境变量 {env_var} 为你的 API Key")
    return api_key