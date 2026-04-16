# Sleep Coach 设计文档 (v1)

## 1. 项目概述

构建一个命令行交互式的 Sleep Coach（睡眠教练）对话 Agent，通过 LLM Function Calling 能力调用 `calculate_sleep_metrics` 工具，基于用户的入睡和起床时间为用户提供个性化的睡眠改善建议。

## 2. 技术选型

- **LLM**: MiniMax M2.7（通过 MiniMax API 调用）
- **配置管理**: YAML 配置文件（不硬编码提示词和参数）
- **工具调用**: LLM Function Calling 机制

## 3. 架构设计

```
.
├── src/
│   ├── coach.py           # 主程序入口
│   ├── client.py          # MiniMax API 客户端（含 Function Calling）
│   ├── config_loader.py  # 配置加载器
│   └── tools.py          # 睡眠计算工具
├── config/
│   ├── config.yaml       # LLM API 配置
│   ├── prompts.yaml      # System Prompt 配置
│   └── tools.yaml        # 工具定义（JSON Schema）
├── docs/v1/
│   ├── design.md         # 设计文档
│   └── execution.md      # 执行文档
├── README.md
└── requirements.txt
```

### 模块职责

| 模块 | 职责 |
|------|------|
| `coach.py` | 主程序入口，处理 CLI 对话循环 |
| `client.py` | MiniMax API 调用，处理工具调用循环 |
| `config_loader.py` | 加载 YAML 配置文件 |
| `tools.py` | 睡眠指标计算函数 |
| `config.yaml` | LLM API 配置（base_url, model, temperature 等） |
| `prompts.yaml` | System Prompt 配置 |
| `tools.yaml` | 工具的 JSON Schema 定义 |

## 4. 配置设计

配置完全外部化到 `config/` 目录下的 YAML 文件中：

- **config.yaml** - LLM API 配置（base_url, model, temperature 等）
- **prompts.yaml** - System Prompt 配置
- **tools.yaml** - 工具的 JSON Schema 定义

详细配置内容见实际配置文件。

## 5. 核心流程

### 5.1 对话状态机

```
┌──────────────┐    用户提供时间    ┌──────────────┐
│   收集信息   │ ───────────────▶  │  调用工具    │
│   状态       │                    │   状态       │
└──────────────┘                    └──────────────┘
       │                                     │
       │                                     ▼
       │                              ┌──────────────┐
       │                              │  给出建议   │
       │                              │   状态      │
       │                              └──────────────┘
       │                                     │
       ▼                                     ▼
┌──────────────┐                    ┌──────────────┐
│ 用户反馈无效 │ ◀─────────────────│   追问原因   │
│              │                    │   并调整建议 │
└──────────────┘                    └──────────────┘
```

### 5.2 Tool Calling 流程

1. LLM 分析用户消息，判断是否需要调用工具
2. 如果需要，生成 tool_calls 请求
3. 代码执行 `calculate_sleep_metrics` 函数
4. 将工具结果注入对话上下文
5. LLM 再次推理，生成最终回复

## 6. 约束遵守

- **System Prompt 控制**: 保持在 300 tokens 以内
- **先收集后建议**: 确保先获取睡眠时间和影响因素
- **Function Calling**: 工具调用必须通过 LLM 自主决策
- **无幻觉**: 所有具体数据必须来自用户输入或工具返回
- **药物边界**: 不推荐药物，建议咨询医生

## 7. 测试设计

### 7.1 测试文件结构

```
tests/
├── __init__.py
├── test_tools.py          # 工具函数测试
├── test_config_loader.py  # 配置加载器测试
└── test_client.py         # 客户端和集成测试
```

### 7.2 测试覆盖

| 测试文件 | 测试内容 |
|----------|----------|
| `test_tools.py` | calculate_sleep_metrics 函数的各种场景测试：充足、睡眠不足、边界值、无效输入 |
| `test_config_loader.py` | YAML 加载、配置获取、API Key 获取、错误处理 |
| `test_client.py` | 客户端初始化、工具执行、工具 schema 结构验证 |

### 7.3 运行测试

```bash
python -m pytest tests/ -v
```

## 8. 对话日志

对话日志记录在 `docs/conversation-logs.md` 中，包含：

### 正向案例
- 正常睡眠不足场景
- 严重睡眠不足场景
- 反馈后调整建议

### 负面案例
- 过早给出建议（未完成信息收集）
- 工具调用后给出幻觉建议
- 重复相同建议（未处理反馈）
- 药物推荐（违反边界约束）
- 超出工具能力边界的问题