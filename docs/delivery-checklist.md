# Sleep Coach 交付物清单

## 项目信息

- **项目名称**：Sleep Coach - 对话式睡眠教练 Agent
- **版本**：v1.0
- **日期**：2026-04-16
- **技术栈**：Python 3.9+ / MiniMax M2.7

---

## 交付物清单

### 1. 源代码

| 文件路径 | 说明 |
|----------|------|
| `src/coach.py` | 主程序入口 |
| `src/client.py` | MiniMax API 客户端 |
| `src/config_loader.py` | 配置加载器 |
| `src/tools.py` | 睡眠计算工具 |
| `config/config.yaml` | LLM API 配置 |
| `config/prompts.yaml` | 提示词配置 |
| `config/tools.yaml` | 工具定义 |
| `requirements.txt` | 项目依赖 |

### 2. 测试代码

| 文件路径 | 说明 |
|----------|------|
| `tests/__init__.py` | 测试包初始化 |
| `tests/test_tools.py` | 工具函数测试（11 个测试） |
| `tests/test_config_loader.py` | 配置加载器测试（6 个测试） |
| `tests/test_client.py` | 客户端和集成测试（6 个测试） |

**测试覆盖**：共 23 个测试用例，全部通过

### 3. 文档

| 文件路径 | 说明 |
|----------|------|
| `README.md` | 项目说明文档 |
| `docs/conversational-coach-assignment.md` | 任务需求文档 |
| `docs/v1/design.md` | 设计文档 |
| `docs/v1/environment.md` | 环境配置文档 |
| `docs/v1/execution.md` | 执行文档 |
| `docs/conversation-logs.md` | 对话日志（含正负面案例） |

### 4. 环境配置

| 配置项 | 值 |
|--------|-----|
| Python 版本 | 3.9+ |
| LLM 模型 | MiniMax-M2.7 |
| API Key 环境变量 | MINIMAX_API_KEY |
| 依赖管理 | uv + 清华源 |

---

## 对话日志

### 正向案例（3 个）

1. **正常睡眠不足场景**：用户工作压力导致睡眠问题
2. **严重睡眠不足场景**：用户熬夜+咖啡因+焦虑
3. **反馈后调整建议**：用户反馈建议无效后调整

### 负面案例（5 个）

1. **过早给出建议**：未完成信息收集
2. **幻觉建议**：工具调用后给出深睡眠比例判断
3. **未处理反馈**：重复相同建议
4. **药物推荐**：违反边界约束
5. **超出工具能力**：回答深睡眠相关问题

详细对话日志见 [docs/conversation-logs.md](docs/conversation-logs.md)

---

## 运行指南

### 环境准备

```bash
# 创建虚拟环境
python3 -m venv .venv

# 安装依赖
.venv/bin/uv pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安装测试依赖
.venv/bin/uv pip install pytest -i https://pypi.tuna.tsinghua.edu.cn/simple

# 设置 API Key
export MINIMAX_API_KEY="your-api-key"
```

### 运行测试

```bash
.venv/bin/python -m pytest tests/ -v
```

### 运行主程序

```bash
python src/coach.py
```

---

## 设计说明

### 实现 Function Calling 时的问题与解决方案

**问题 1：工具定义格式错误**
- 错误信息：`invalid params, invalid tool type (2013)`
- 原因：MiniMax API 要求工具定义必须包含 `type: function` 字段作为顶层包装
- 解决：将 `config/tools.yaml` 中的工具定义从平铺结构改为嵌套结构

**问题 2：tool_calls 对象序列化**
- 原因：OpenAI SDK 返回的 tool_calls 对象包含额外属性，直接传入会导致序列化问题
- 解决：在 `client.py` 中手动构建符合 API 要求的 tool_calls 格式

**问题 3：配置外部化**
- 将 System Prompt、工具定义、模型参数全部放入 YAML 配置文件，便于调整而不修改代码

### 设计取舍

- **配置优先**：所有提示词和参数通过 YAML 管理，不硬编码，方便迭代优化
- **轻量实现**：不使用复杂的状态机，依靠 LLM 自身的推理能力判断对话阶段
- **边界清晰**：在 System Prompt 中明确约束药物推荐边界，确保合规
- **测试完整**：增加单元测试确保核心逻辑正确，同时记录对话日志便于验证

---

## 验收标准检查

| 验收项 | 状态 |
|--------|------|
| System Prompt 控制在 300 tokens 以内 | ✅ |
| Coach 不得在完成信息收集之前给出建议 | ✅ |
| 工具调用必须通过 LLM function calling 实现 | ✅ |
| 代码可独立运行，API Key 通过环境变量注入 | ✅ |
| 建议必须基于用户数据，不得包含幻觉 | ✅ |
| 遵守健康类产品安全边界（药物推荐） | ✅ |
| 包含完整对话日志（正向+负面案例） | ✅ |
| 包含单元测试 | ✅ |
| README.md 包含运行说明和设计说明 | ✅ |