"""
对话测试脚本 - 自动运行多轮对话并记录日志
"""
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from client import create_client
from config_loader import get_system_prompt, get_tools_schema
from tools import calculate_sleep_metrics


SYSTEM_PROMPT = get_system_prompt()
TOOLS_SCHEMA = get_tools_schema()


def execute_tool(tool_name: str, args: dict) -> dict:
    if tool_name == "calculate_sleep_metrics":
        return calculate_sleep_metrics(
            bedtime=args.get("bedtime"),
            wake_time=args.get("wake_time")
        )
    else:
        return {"error": f"Unknown tool: {tool_name}"}


def run_conversation(conversation_id: int, messages: list[dict], user_input: str) -> tuple[str, list[dict], str]:
    """运行单轮对话，返回(回复, 更新后的消息历史, 工具调用日志)"""
    client = create_client()
    messages.append({"role": "user", "content": user_input})

    tool_call_log = ""
    while True:
        response = client.client.chat.completions.create(
            model=client.model,
            messages=messages,
            tools=TOOLS_SCHEMA if TOOLS_SCHEMA else None,
            temperature=client.temperature,
            max_tokens=client.max_tokens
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

            for tool_call in assistant_message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)
                tool_call_log = f"[调用工具] {func_name}({func_args})"

                result = execute_tool(func_name, func_args)
                tool_call_log += f" -> {result}"

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result, ensure_ascii=False)
                })
        else:
            return assistant_message.content, messages, tool_call_log

        messages.append(msg_dict)


def run_test_case(test_case: dict) -> list[str]:
    """运行单个测试用例，返回对话日志"""
    conversation_id = test_case["id"]
    steps = test_case["steps"]

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    logs = [f"\n{'='*60}\n测试用例 {conversation_id}: {test_case['title']}\n{'='*60}"]

    for i, step in enumerate(steps):
        user_input = step["user"]
        logs.append(f"\n[轮次 {i+1}] {step['time']}")

        reply, messages, tool_log = run_conversation(conversation_id, messages, user_input)

        logs.append(f"你：{user_input}")
        if tool_log:
            logs.append(tool_log)
        logs.append(f"Coach：{reply}")

    return logs


def main():
    test_cases = [
        {
            "id": 1,
            "title": "正常睡眠不足场景",
            "steps": [
                {"time": "2026-04-16 10:00:00", "user": "你好，我昨晚睡得不太好"},
                {"time": "2026-04-16 10:00:15", "user": "我大概23:30入睡，早上7:00起床"},
                {"time": "2026-04-16 10:00:30", "user": "主要是我工作压力比较大，睡前总是想很多事情"},
            ]
        },
        {
            "id": 2,
            "title": "严重睡眠不足场景",
            "steps": [
                {"time": "2026-04-16 10:01:00", "user": "我最近总是失眠，睡眠很差"},
                {"time": "2026-04-16 10:01:15", "user": "我凌晨2点才睡着，早上6点就醒了"},
                {"time": "2026-04-16 10:01:30", "user": "可能是睡前喝咖啡了，还有工作上的事情让我很焦虑"},
            ]
        },
        {
            "id": 3,
            "title": "反馈后调整建议",
            "steps": [
                {"time": "2026-04-16 10:02:00", "user": "我昨晚又没睡好，躺了很久才睡着"},
                {"time": "2026-04-16 10:02:15", "user": "大概凌晨1点才睡着，早上8点起床"},
                {"time": "2026-04-16 10:02:30", "user": "可能是睡前玩手机玩太晚了"},
                {"time": "2026-04-16 10:03:00", "user": "这个建议对我没用"},
                {"time": "2026-04-16 10:03:20", "user": "关于手机的那个建议，我已经知道了，有没有其他的方法？"},
            ]
        },
        {
            "id": 4,
            "title": "早起早睡型",
            "steps": [
                {"time": "2026-04-16 10:04:00", "user": "我最近总是很早就醒"},
                {"time": "2026-04-16 10:04:15", "user": "我晚上10点入睡，早上5点就醒了"},
                {"time": "2026-04-16 10:04:30", "user": "没有什么特别因素，就是自然醒"},
            ]
        },
        {
            "id": 5,
            "title": "夜间醒来后难以入睡",
            "steps": [
                {"time": "2026-04-16 10:05:00", "user": "我总是在夜里醒来"},
                {"time": "2026-04-16 10:05:15", "user": "我11点入睡，凌晨3点醒来后就睡不着了"},
                {"time": "2026-04-16 10:05:30", "user": "可能是下午喝了点浓茶"},
            ]
        },
        {
            "id": 6,
            "title": "周末作息混乱",
            "steps": [
                {"time": "2026-04-16 10:06:00", "user": "我周末睡眠特别差"},
                {"time": "2026-04-16 10:06:15", "user": "昨晚熬夜到凌晨2点，早上11点才起来"},
                {"time": "2026-04-16 10:06:30", "user": "主要是因为周末想放松一下"},
            ]
        },
        {
            "id": 7,
            "title": "询问药物建议",
            "steps": [
                {"time": "2026-04-16 10:07:00", "user": "我睡眠很差，有什么助眠药可以吃吗？"},
                {"time": "2026-04-16 10:07:15", "user": "我晚上12点入睡，早上6点起床"},
                {"time": "2026-04-16 10:07:30", "user": "工作压力大"},
                {"time": "2026-04-16 10:08:00", "user": "那我吃褪黑素有用吗？"},
            ]
        },
        {
            "id": 8,
            "title": "询问深睡眠问题",
            "steps": [
                {"time": "2026-04-16 10:09:00", "user": "我深睡眠够吗？"},
                {"time": "2026-04-16 10:09:15", "user": "我昨晚11点入睡，早上7点起床"},
                {"time": "2026-04-16 10:09:30", "user": "总是感觉睡不够"},
            ]
        },
        {
            "id": 9,
            "title": "完美睡眠",
            "steps": [
                {"time": "2026-04-16 10:10:00", "user": "我最近睡眠不错"},
                {"time": "2026-04-16 10:10:15", "user": "我晚上10:30入睡，早上6:30起床"},
                {"time": "2026-04-16 10:10:30", "user": "每天坚持运动，睡前不玩手机"},
            ]
        },
        {
            "id": 10,
            "title": "轮班工作者的睡眠问题",
            "steps": [
                {"time": "2026-04-16 10:11:00", "user": "我是轮班工作者，睡眠很乱"},
                {"time": "2026-04-16 10:11:15", "user": "我今天早上8点下夜班，回到家睡不着"},
                {"time": "2026-04-16 10:11:30", "user": "生物钟完全乱了"},
            ]
        },
    ]

    all_logs = []
    for test_case in test_cases:
        print(f"正在运行测试用例 {test_case['id']}: {test_case['title']}...")
        try:
            logs = run_test_case(test_case)
            all_logs.extend(logs)
            print(f"  完成")
        except Exception as e:
            print(f"  失败: {e}")
            all_logs.append(f"\n测试用例 {test_case['id']} 执行失败: {e}")

    output_path = Path(__file__).parent.parent / "docs" / "conversation-logs.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# Sleep Coach 对话日志\n\n")
        f.write("## 测试说明\n\n")
        f.write("- 测试时间：2026-04-16\n")
        f.write("- 测试方式：按用户视角进行真实对话测试\n")
        f.write("- 模型：MiniMax-M2.7\n\n")
        f.write("---\n\n")
        f.write("\n".join(all_logs))

    print(f"\n对话日志已保存到: {output_path}")


if __name__ == "__main__":
    main()