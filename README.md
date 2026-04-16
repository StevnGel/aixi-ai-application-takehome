# Sleep Coach - 对话式睡眠教练 Agent

一个基于 LLM Function Calling 的对话式睡眠教练，帮助用户改善睡眠质量。

## 技术栈

- **Python**: 3.9+
- **LLM**: MiniMax M2.7
- **配置管理**: YAML 配置文件

## 项目结构

```
.
├── src/
│   ├── coach.py           # 主程序
│   ├── client.py          # MiniMax API 客户端
│   ├── config_loader.py   # 配置加载器
│   └── tools.py           # 睡眠计算工具
├── config/
│   ├── config.yaml        # LLM API 配置
│   ├── prompts.yaml       # 提示词配置
│   └── tools.yaml        # 工具定义
├── docs/                  # 设计文档
├── requirements.txt
└── README.md
```

## 环境配置

1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

2. 设置环境变量：
   ```bash
   export MINIMAX_API_KEY="your-api-key"
   ```

## 运行方式

```bash
python src/coach.py
```

## 对话示例

```
你：你好，我昨晚睡得不太好
Coach：你好！让我来帮你分析一下睡眠情况。请告诉我你昨晚大概几点入睡，几点起床？

你：我大概23:30入睡，早上7:00起床
Coach：（调用 calculate_sleep_metrics 工具）根据你的睡眠数据，你昨晚睡了 7.5 小时，睡眠质量标签为"充足"。以下是一些建议...

你：这个建议对我没用
Coach：明白，告诉我哪里不合适？我可以帮你调整建议。
```

## 设计说明

### 实现 Function Calling 时的问题与解决方案

1. **工具调用格式兼容性**：MiniMax 的 Function Calling 格式与 OpenAI SDK 兼容，使用 `openai` Python SDK 配合自定义 base_url 即可调用。
2. **工具调用循环处理**：需要实现循环机制，当 LLM 返回 tool_calls 时执行工具并将结果注入上下文，再次调用直到返回纯文本回复。
3. **配置外部化**：将 System Prompt、工具定义、模型参数全部放入 YAML 配置文件，便于调整而不修改代码。

### 设计取舍

- **配置优先**：所有提示词和参数通过 YAML 管理，不硬编码，方便迭代优化
- **轻量实现**：不使用复杂的状态机，依靠 LLM 自身的推理能力判断对话阶段
- **边界清晰**：在 System Prompt 中明确约束药物推荐边界，确保合规

## 许可证

MIT