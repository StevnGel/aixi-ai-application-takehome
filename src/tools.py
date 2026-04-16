"""
题目提供的工具函数 — 候选人无需修改此文件的业务逻辑。
候选人的任务是：将此函数封装为 LLM tool，让 Coach 通过 function calling 自主调用它。
"""

from datetime import datetime, timedelta


def calculate_sleep_metrics(bedtime: str, wake_time: str) -> dict:
    """
    根据用户自述的入睡时间和起床时间，计算睡眠时长和质量标签。

    参数：
        bedtime   — 入睡时间，格式 "HH:MM"，例如 "23:30"
        wake_time — 起床时间，格式 "HH:MM"，例如 "07:00"

    返回：
        {
            "sleep_duration_hours": float,       # 睡眠时长（小时）
            "sleep_efficiency_label": str,        # 质量标签
            "recommendation_focus": str           # 建议重点方向（供 Coach 参考）
        }
    """
    fmt = "%H:%M"
    try:
        bt = datetime.strptime(bedtime, fmt)
        wt = datetime.strptime(wake_time, fmt)
    except ValueError:
        raise ValueError(f"时间格式错误，请使用 HH:MM 格式，收到：bedtime={bedtime}, wake_time={wake_time}")

    if wt <= bt:
        wt += timedelta(days=1)

    duration_hours = round((wt - bt).seconds / 3600, 1)

    if duration_hours >= 7.5:
        label = "充足"
        focus = "睡眠时长良好，可重点关注睡眠质量和规律性"
    elif duration_hours >= 6.0:
        label = "轻度不足"
        focus = "睡眠时长略短，建议关注入睡时间和作息规律"
    elif duration_hours >= 4.5:
        label = "明显不足"
        focus = "睡眠时长严重偏短，需优先解决睡眠时长问题"
    else:
        label = "严重不足"
        focus = "睡眠时长极度不足，建议用户考虑就医或寻求专业帮助"

    return {
        "sleep_duration_hours": duration_hours,
        "sleep_efficiency_label": label,
        "recommendation_focus": focus,
    }
