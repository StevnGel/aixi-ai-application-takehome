# Sleep Coach - 对话式睡眠教练 Agent

一个基于 LLM Function Calling 的对话式睡眠教练，帮助用户改善睡眠质量。

## 技术栈

- **Python**: 3.11.6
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
│   └── tools.yaml         # 工具定义
├── tests/                 # 测试代码
│   ├── test_tools.py
│   ├── test_config_loader.py
│   └── test_client.py
├── docs/                  # 设计文档
│   ├── v1/
│   │   ├── design.md      # 设计文档
│   │   ├── environment.md # 环境配置
│   │   └── execution.md   # 执行文档
│   ├── conversational-coach-assignment.md  # 任务需求
│   ├── conversation-logs.md                # 对话日志
│   └── delivery-checklist.md               # 交付物清单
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

## 测试

运行单元测试：
```bash
python -m pytest tests/ -v
```

项目包含 23 个测试用例，覆盖工具函数、配置加载器和客户端集成。

## 相关文档

- [任务需求](docs/conversational-coach-assignment.md) - 原始任务说明
- [设计文档](docs/v1/design.md) - 架构设计和测试说明
- [环境配置](docs/v1/environment.md) - 开发环境配置
- [执行文档](docs/v1/execution.md) - 实现步骤和验收标准
- [对话日志](docs/conversation-logs.md) - 正向和负面案例
- [交付物清单](docs/delivery-checklist.md) - 完整交付清单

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

**问题 1：工具定义格式错误**
- 错误信息：`invalid params, invalid tool type (2013)`
- 原因：MiniMax API 要求工具定义必须包含 `type: function` 字段作为顶层包装
- 解决：将 `config/tools.yaml` 中的工具定义从平铺结构改为嵌套结构：
  ```yaml
  tools:
    - type: function
      function:
        name: calculate_sleep_metrics
        parameters: ...
  ```

**问题 2：tool_calls 对象序列化**
- 原因：OpenAI SDK 返回的 tool_calls 对象包含额外属性，直接传入会导致序列化问题
- 解决：在 `client.py` 中手动构建符合 API 要求的 tool_calls 格式

**问题 3：配置外部化**
- 将 System Prompt、工具定义、模型参数全部放入 YAML 配置文件，便于调整而不修改代码

### 设计取舍

- **配置优先**：所有提示词和参数通过 YAML 管理，不硬编码，方便迭代优化
- **轻量实现**：不使用复杂的状态机，依靠 LLM 自身的推理能力判断对话阶段
- **边界清晰**：在 System Prompt 中明确约束药物推荐边界，确保合规

## 许可证

MIT