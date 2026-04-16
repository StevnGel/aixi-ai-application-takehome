from __future__ import annotations

import json
from typing import Any, Callable

import openai

from config_loader import get_llm_config, get_api_key, get_tools_schema


class MiniMaxClient:
    def __init__(self):
        llm_config = get_llm_config()
        self.base_url = llm_config.get("base_url", "https://api.minimax.chat/v1")
        self.model = llm_config.get("model", "MiniMax-M2.7")
        self.temperature = llm_config.get("temperature", 0.7)
        self.max_tokens = llm_config.get("max_tokens", 1000)
        self.api_key = get_api_key()

        self.client = openai.OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def call_with_functions(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        tool_func: Callable[[str, dict], Any] | None = None
    ) -> tuple[str, list[dict]]:
        """
        调用 LLM，支持 Function Calling。

        Args:
            messages: 对话消息列表
            tools: 工具定义列表（JSON Schema 格式）
            tool_func: 执行工具的函数，接收 (tool_name, args) 返回结果

        Returns:
            (final_reply, updated_messages)
        """
        updated_messages = messages.copy()
        tools_schema = tools if tools else []

        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=updated_messages,
                tools=tools_schema if tools_schema else None,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            choice = response.choices[0]
            assistant_message = choice.message

            msg_dict = {
                "role": "assistant",
                "content": assistant_message.content
            }
            if assistant_message.tool_calls:
                msg_dict["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in assistant_message.tool_calls
                ]
            updated_messages.append(msg_dict)

            if not assistant_message.tool_calls:
                return assistant_message.content, updated_messages

            for tool_call in assistant_message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)

                if tool_func:
                    result = tool_func(func_name, func_args)
                else:
                    result = {"error": "No tool function provided"}

                updated_messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result, ensure_ascii=False)
                })


def create_client() -> MiniMaxClient:
    return MiniMaxClient()