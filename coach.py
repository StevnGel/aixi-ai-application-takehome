"""
Sleep Coach 模板文件

请只填写标注了 # TODO 的三个部分，不要修改其他代码。
完成后可以直接运行此文件在命令行测试：
    python coach.py
"""

from __future__ import annotations

import json
import os

# TODO 1:  根据你选择的 LLM SDK，在这里 import 对应的库

from tools import calculate_sleep_metrics


# ---------------------------------------------------------------------------
# TODO 2: 填写你的 System Prompt
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """
在这里写你的 system prompt
"""


# ---------------------------------------------------------------------------
# TODO 3: 实现 call_llm()
# ---------------------------------------------------------------------------
# 在这里定义 tool schema，并实现完整的 LLM 调用逻辑（包括工具调用处理）。
# Tool schema 格式参考你使用的 SDK 文档（OpenAI / Anthropic / 其他均可）。

def call_llm(messages: list[dict]) -> tuple[str, list[dict]]:
    """
    接收完整对话历史（含 system message），返回本轮回复及更新后的消息列表。

    Returns:
        (reply, updated_messages)
        - reply: Coach 最终回复的纯文本字符串
        - updated_messages: 完整消息历史，包含 tool call、tool result 及最终 assistant 回复
    """
    # 在这里实现你的 LLM 调用逻辑
    raise NotImplementedError("请实现 call_llm()")


# ---------------------------------------------------------------------------
# 以下代码由题目预写，请勿修改
# ---------------------------------------------------------------------------

def chat(user_message: str, history: list[dict]) -> tuple[str, list[dict]]:
    """
    单轮对话接口。

    Args:
        user_message: 用户本轮输入
        history:      之前的对话历史（不含 system message）

    Returns:
        (coach_reply, updated_history)
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
    messages.append({"role": "user", "content": user_message})
    reply, updated_messages = call_llm(messages)
    updated_history = [
        m for m in updated_messages
        if (m.get("role") if isinstance(m, dict) else getattr(m, "role", None)) != "system"
    ]
    return reply, updated_history


def run_cli():
    """命令行交互入口，本地测试用。"""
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
