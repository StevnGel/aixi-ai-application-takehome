# Sleep Coach 执行文档 (v1)

## 1. 实际文件结构

```
.
├── src/                     # 代码目录（与 docs 同级）
│   ├── coach.py            # 主程序入口
│   ├── client.py           # MiniMax API 客户端
│   ├── config_loader.py   # 配置加载器
│   └── tools.py            # 睡眠计算工具
├── config/                  # 配置目录
│   ├── config.yaml         # LLM API 配置
│   ├── prompts.yaml        # 提示词配置
│   └── tools.yaml          # 工具定义
├── docs/
│   └── v1/
│       ├── design.md       # 设计文档
│       └── execution.md    # 执行文档（本文件）
├── README.md
└── requirements.txt
```

## 2. 实现步骤

### 2.1 步骤 1：创建配置模块

在项目根目录创建 `config/` 目录和配置文件：

- **config.yaml**: MiniMax API 配置
- **prompts.yaml**: System Prompt（控制在 300 tokens 以内）
- **tools.yaml**: `calculate_sleep_metrics` 的 JSON Schema

### 2.2 步骤 2：实现配置加载器

创建 `src/config_loader.py`:
- 读取 `config/` 目录下的 YAML 配置文件
- 提供 `load_config()`, `load_prompts()`, `load_tools()` 函数
- 提供 `get_system_prompt()`, `get_tools_schema()` 等便捷函数
- 从环境变量读取 API Key

### 2.3 步骤 3：实现 MiniMax API 客户端

创建 `src/client.py`:
- 使用 OpenAI SDK 配合 MiniMax base_url
- 实现 `MiniMaxClient.call_with_functions()` 方法
- 处理函数调用（Function Calling）
- 解析 tool_calls，执行工具函数
- 将结果注入上下文，再次调用直到返回纯文本

### 2.4 步骤 4：创建主程序

创建 `src/coach.py`:
- 导入配置加载器和 client 模块
- 加载 `prompts.yaml` 中的 System Prompt
- 加载 `tools.yaml` 中的工具定义
- 实现 `call_llm()` 函数：
  - 加载配置
  - 构造 tool schema
  - 调用 MiniMax API
  - 处理工具调用循环
  - 返回最终回复
- 实现 CLI 对话循环

### 2.5 步骤 5：测试

- 运行 `python src/coach.py`
- 测试完整对话流程
- 验证工具调用是否正确触发
- 检查建议是否基于数据（无幻觉）

## 3. 关键实现细节

### 3.1 MiniMax API 调用

使用 OpenAI SDK 配合自定义 base_url：
```python
client = openai.OpenAI(
    api_key=api_key,
    base_url="https://api.minimax.chat/v1"
)
```

### 3.2 工具调用循环处理

```python
def call_with_functions(messages, tools, tool_func):
    while True:
        response = client.chat.completions.create(
            model="MiniMax-M2.7",
            messages=messages,
            tools=tools
        )
        
        if response.choices[0].message.tool_calls:
            # 执行工具
            for tool_call in response.choices[0].message.tool_calls:
                result = tool_func(
                    tool_call.function.name,
                    json.loads(tool_call.function.arguments)
                )
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result)
                })
        else:
            return response.choices[0].message.content
```

### 3.3 环境变量

运行时需要设置：
```bash
export MINIMAX_API_KEY="your-api-key"
```

## 4. 验收标准

- [x] coach.py 可独立运行
- [x] 对话流程：收集信息 → 工具调用 → 给出建议
- [x] 工具调用通过 LLM 自主决策触发
- [x] 建议内容引用工具返回的具体数据
- [x] System Prompt 控制在 300 tokens 以内
- [x] 无硬编码配置，所有配置通过 YAML 文件管理
- [x] 遵守药物和健康安全边界

## 5. 测试执行

### 5.1 单元测试

项目包含完整的单元测试，运行方式：

```bash
# 激活虚拟环境
source .venv/bin/activate

# 运行所有测试
python -m pytest tests/ -v

# 查看测试覆盖
python -m pytest tests/ -v --tb=short
```

### 5.2 对话测试

```bash
# 运行主程序进行手动对话测试
python src/coach.py
```

### 5.3 测试文件说明

| 文件 | 覆盖内容 |
|------|----------|
| `tests/test_tools.py` | calculate_sleep_metrics 函数逻辑 |
| `tests/test_config_loader.py` | 配置加载和环境变量处理 |
| `tests/test_client.py` | 客户端初始化和工具集成 |