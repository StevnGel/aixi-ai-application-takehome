from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).parent.parent
load_dotenv(PROJECT_ROOT / ".env.local", override=False)

CONFIG_DIR = PROJECT_ROOT / "config"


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
        env_file = PROJECT_ROOT / ".env.local"
        if not env_file.exists():
            raise ValueError(
                f"未找到 API Key。请执行以下步骤：\n"
                f"1. 复制 .env.example 为 .env.local\n"
                f"2. 在 .env.local 中填入你的 {env_var}\n"
                f"例如：cp .env.example .env.local"
            )
        raise ValueError(f"请在 .env.local 中设置 {env_var} 为你的 API Key")
    return api_key