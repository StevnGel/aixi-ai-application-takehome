import pytest
import sys
import os
from pathlib import Path
from unittest.mock import patch, mock_open

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config_loader import (
    get_system_prompt,
    get_tools_schema,
    get_llm_config,
    get_api_key,
    load_yaml
)


class TestConfigLoader:
    """测试配置加载器"""

    def test_load_yaml(self):
        """测试 YAML 文件加载"""
        result = load_yaml("config.yaml")
        assert "llm" in result

    def test_get_llm_config(self):
        """测试获取 LLM 配置"""
        config = get_llm_config()
        assert "base_url" in config
        assert "model" in config
        assert "temperature" in config
        assert config["model"] == "MiniMax-M2.7"

    def test_get_tools_schema(self):
        """测试获取工具定义"""
        schema = get_tools_schema()
        assert isinstance(schema, list)
        assert len(schema) > 0
        assert schema[0]["type"] == "function"
        assert "function" in schema[0]
        assert schema[0]["function"]["name"] == "calculate_sleep_metrics"

    def test_get_system_prompt(self):
        """测试获取 System Prompt"""
        prompt = get_system_prompt()
        assert isinstance(prompt, str)
        assert len(prompt) > 0
        assert "Sleep Coach" in prompt

    @patch.dict(os.environ, {"MINIMAX_API_KEY": "test-key-123"})
    def test_get_api_key_from_env(self):
        """测试从环境变量获取 API Key"""
        with patch("config_loader.get_llm_config") as mock_config:
            mock_config.return_value = {"api_key_env": "MINIMAX_API_KEY"}
            api_key = get_api_key()
            assert api_key == "test-key-123"

    def test_get_api_key_missing(self):
        """测试缺少 API Key 时的错误处理"""
        original_env = os.environ.get("MISSING_API_KEY_TEST")
        if "MISSING_API_KEY_TEST" in os.environ:
            del os.environ["MISSING_API_KEY_TEST"]
        try:
            with patch("config_loader.get_llm_config") as mock_config:
                mock_config.return_value = {"api_key_env": "MISSING_API_KEY_TEST"}
                with pytest.raises(ValueError, match="请在 .env.local 中设置"):
                    get_api_key()
        finally:
            if original_env is not None:
                os.environ["MISSING_API_KEY_TEST"] = original_env