import pytest
import json
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


class TestMiniMaxClient:
    """测试 MiniMax 客户端"""

    def test_client_initialization(self):
        """测试客户端初始化"""
        from client import MiniMaxClient
        with patch("client.get_llm_config") as mock_config, \
             patch("client.get_api_key") as mock_key, \
             patch("client.openai.OpenAI"):
            mock_config.return_value = {
                "base_url": "https://api.minimax.chat/v1",
                "model": "MiniMax-M2.7",
                "temperature": 0.7,
                "max_tokens": 1000
            }
            mock_key.return_value = "test-key"
            client = MiniMaxClient()
            assert client.model == "MiniMax-M2.7"
            assert client.temperature == 0.7

    def test_execute_tool_calculate_sleep_metrics(self):
        """测试工具执行"""
        from coach import execute_tool
        result = execute_tool("calculate_sleep_metrics", {
            "bedtime": "23:00",
            "wake_time": "07:00"
        })
        assert result["sleep_duration_hours"] == 8.0
        assert result["sleep_efficiency_label"] == "充足"

    def test_execute_tool_unknown(self):
        """测试未知工具处理"""
        from coach import execute_tool
        result = execute_tool("unknown_tool", {})
        assert "error" in result
        assert "Unknown tool" in result["error"]


class TestToolIntegration:
    """测试工具集成"""

    def test_tool_schema_structure(self):
        """测试工具 schema 结构"""
        from config_loader import get_tools_schema
        schema = get_tools_schema()
        assert len(schema) > 0

        tool = schema[0]
        assert tool["type"] == "function"
        assert "function" in tool

        func = tool["function"]
        assert func["name"] == "calculate_sleep_metrics"
        assert "parameters" in func
        assert "bedtime" in func["parameters"]["properties"]
        assert "wake_time" in func["parameters"]["properties"]

    def test_tool_parameters_required(self):
        """测试工具参数必填项"""
        from config_loader import get_tools_schema
        schema = get_tools_schema()
        func = schema[0]["function"]
        required = func["parameters"].get("required", [])
        assert "bedtime" in required
        assert "wake_time" in required