"""
Sleep Coach 主程序

运行方式：
    python src/coach.py

环境变量：
    MINIMAX_API_KEY - MiniMax API Key
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config_loader import get_system_prompt, get_tools_schema
from client import create_client
from tools import calculate_sleep_metrics


SYSTEM_PROMPT = get_system_prompt()

TOOLS_SCHEMA = get_tools_schema()

_client = None


def get_client():
    global _client
    if _client is None:
        _client = create_client()
    return _client


def execute_tool(tool_name: str, args: dict) -> dict:
    if tool_name == "calculate_sleep_metrics":
        return calculate_sleep_metrics(
            bedtime=args.get("bedtime"),
            wake_time=args.get("wake_time")
        )
    else:
        return {"error": f"Unknown tool: {tool_name}"}


def call_llm(messages: list[dict]) -> tuple[str, list[dict]]:
    client = get_client()
    return client.call_with_functions(
        messages=messages,
        tools=TOOLS_SCHEMA,
        tool_func=execute_tool
    )


def chat(user_message: str, history: list[dict]) -> tuple[str, list[dict]]:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
    messages.append({"role": "user", "content": user_message})
    reply, updated_messages = call_llm(messages)
    updated_history = [
        m for m in updated_messages
        if (m.get("role") if isinstance(m, dict) else getattr(m, "role", None)) != "system"
    ]
    return reply, updated_history


def run_cli():
    print("Sleep Coach 已启动（输入 'quit' 退出）\n")
    history = []
    while True:
        try:
            user_input = input("你：").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if user_input.lower() in ("quit", "exit", "退出", "q"):
            break
        if not user_input:
            continue
        reply, history = chat(user_input, history)
        print(f"\nCoach：{reply}\n")


if __name__ == "__main__":
    run_cli()