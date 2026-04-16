# 环境配置规范

## 1. 初始化环境

创建虚拟环境（项目根目录下）：

```bash
python3 -m venv .venv
```

## 2. 安装 uv（清华源）

在 `.venv` 中安装 `uv` 包管理工具：

```bash
.venv/bin/pip install uv -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 3. 安装项目依赖

使用 `uv` 安装 `requirements.txt` 中的依赖（清华源）：

```bash
.venv/bin/uv pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 4. 依赖更新流程

当 `requirements.txt` 中的依赖需要更新时，执行以下步骤：

1. 修改 `requirements.txt` 文件
2. 使用 uv 重新安装：

```bash
.venv/bin/uv pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

或者升级特定包：

```bash
.venv/bin/uv pip install <package-name> --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 5. 一键初始化脚本

可以将上述步骤合并为一次性执行：

```bash
# 创建虚拟环境
python3 -m venv .venv

# 安装 uv
.venv/bin/pip install uv -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安装依赖
.venv/bin/uv pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 6. 常用命令

| 操作 | 命令 |
|------|------|
| 激活环境 | `source .venv/bin/activate` |
| 查看已安装包 | `.venv/bin/pip list` |
| 导出当前依赖 | `.venv/bin/pip freeze > requirements.txt` |
| 卸载包 | `.venv/bin/uv pip uninstall <package-name>` |

## 7. 注意事项

- 所有 pip/uv 操作都使用清华源 `https://pypi.tuna.tsinghua.edu.cn/simple`
- 确保虚拟环境路径为项目根目录下的 `.venv`
- 更新依赖后建议运行代码验证兼容性