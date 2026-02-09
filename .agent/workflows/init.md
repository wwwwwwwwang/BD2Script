---
description: 初始化项目环境，加载记忆并准备开发环境
---

# 初始化流程 `/init`

## 步骤

1. **加载项目记忆**
   - 调用 `记忆(ji)` MCP 回忆此项目相关的所有规则、偏好和上下文
   - 显示已加载的记忆摘要

2. **项目概览**
   - 识别项目类型和技术栈
   - 输出项目基本结构信息

3. **环境检查**
   - 检查 Python 虚拟环境 `.venv` 是否存在
   - 检查依赖目录 `deps` 中 MaaFramework 是否已下载
   - 检查 OCR 模型资源 `assets/resource/model/ocr/` 是否完整

4. **显示状态报告**
   - 输出项目就绪状态
   - 列出任何缺失的依赖或资源

## 项目信息

- **项目名称**: BD2Script
- **框架**: MaaFramework (自动化/黑盒测试框架)
- **主要技术**: Python
- **入口点**: `python -m agent.main [device_uuid]`

## 常用命令

```bash
# 激活虚拟环境
.\.venv\Scripts\activate

# 启动可视化流水线编辑器
mpelb

# 启动 MaaDebugger
python -m MaaDebugger --port 8080

# 运行自定义 agent
python -m agent.main <device_uuid>
```
