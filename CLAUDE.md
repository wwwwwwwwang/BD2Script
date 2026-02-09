# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个基于 [MaaFramework](https://github.com/MaaXYZ/MaaFramework) 的自动化黑盒测试项目，用于游戏自动化任务（BD2Script）。项目使用 Python 开发，通过图像识别和自动化控制实现游戏任务自动化。

## 核心架构

### 1. MaaFramework 集成模式

项目基于 MaaFramework 的 Agent 模式运行：
- **AgentServer**: 负责与 MaaFramework 通信的服务端
- **CustomAction**: 自定义动作类，通过装饰器 `@AgentServer.custom_action()` 注册
- **Context**: 提供任务上下文，包含 tasker、controller、识别接口等
- **Pipeline**: JSON 配置文件定义任务流程和识别规则

### 2. 项目结构

```
agent/
├── main.py                    # Agent 服务入口点
├── custom/
│   └── action/               # 自定义动作模块
│       ├── custom_fishing.py # 钓鱼自动化逻辑
│       ├── custom_next.py    # 下一步动作
│       └── click_items.py    # 商品点击动作
└── utils/
    └── logger.py             # 日志工具

assets/
├── config/                   # 配置文件
├── resource/
│   ├── pipeline/            # 任务流水线 JSON 配置
│   │   ├── Fishing.json     # 钓鱼任务流程
│   │   └── custom_demo.json # 示例任务
│   └── model/ocr/           # OCR 模型文件（不在 git 中）

config/
└── maa_option.json          # Maa 选项配置
```

### 3. 自定义动作开发模式

所有自定义动作遵循以下模式：

```python
from maa.agent.agent_server import AgentServer
from maa.custom_action import CustomAction
from maa.context import Context

@AgentServer.custom_action("动作名称")
class 动作类名(CustomAction):
    def run(self, context: Context, argv: CustomAction.RunArg) -> CustomAction.RunResult:
        # 1. 解析自定义参数
        argv_dict = json.loads(argv.custom_action_param)

        # 2. 使用 context 进行截图/识别/点击
        image = context.tasker.controller.post_screencap().wait().get()
        result = context.run_recognition("识别任务名", image)
        context.tasker.controller.post_click(x, y).wait()

        # 3. 返回结果
        return CustomAction.RunResult(success=True)
```

**关键 API**：
- `context.tasker.controller.post_screencap().wait().get()`: 截取屏幕
- `context.run_recognition(task_name, image, override)`: 运行识别任务
- `context.run_task(task_name)`: 执行完整任务（识别+动作）
- `context.tasker.controller.post_click(x, y).wait()`: 发送点击

### 4. Pipeline 配置规则

Pipeline JSON 文件定义任务流程，支持：
- **识别类型**: `DirectHit`（模板匹配）、`ColorMatch`（颜色匹配）、`OCR`（文字识别）
- **动作类型**: `Click`、`CustomAction`、`Wait`
- **参数覆盖**: 使用 `pipeline_override` 动态修改识别参数（如 ROI 区域）

识别结果类型：
- `BoxAndCountResult`: 包含 box（Rect）和 count（数量）
- `ColorMatchResult`: 颜色匹配结果
- `Rect`: 矩形区域 (x, y, w, h)

## 开发命令

### 环境设置

```bash
# 创建虚拟环境（Python 3.12）
py -3.12 -m venv .venv

# 激活虚拟环境（Windows Git Bash）
./.venv/Scripts/activate

# 激活虚拟环境（Windows CMD）
.\.venv\Scripts\activate
```

### 安装依赖

```bash
# 安装 MaaFramework Python 绑定
python -m pip install MaaFW

# 安装 MaaDebugger（调试工具）
python -m pip install MaaDebugger

# 更新工具
python -m pip install MaaDebugger MaaFW --upgrade
```

### 运行 Agent

```bash
# 启动自定义 Agent（需要 socket_id）
python -m agent.main <socket_id>

# 示例
python -m agent.main 0ef574df-94a8-4e4d-8b49-3d61a8a42619
python -m agent.main 2e2afd3b-aa6f-46b1-bdf7-c3f3cfc57abf
```

### 调试工具

```bash
# 启动 MaaDebugger（默认端口 8080）
python -m MaaDebugger

# 指定端口
python -m MaaDebugger --port 8080

# 启动可视化流水线编辑器（在 assets 目录下）
cd assets
mpelb
```

### 资源检查

```bash
# 检查资源文件完整性
python check_resource.py
```

## 重要注意事项

### OCR 模型文件

OCR 模型文件（`assets/resource/model/ocr/`）**不在 git 仓库中**，需要手动下载：
1. 下载 [ppocr_v5.zip](https://download.maafw.xyz/MaaCommonAssets/OCR/ppocr_v5/ppocr_v5-zh_cn.zip)
2. 解压到 `assets/resource/model/ocr/` 确保包含：
   - `det.onnx`
   - `rec.onnx`
   - `keys.txt`

### 添加新的自定义动作

1. 在 `agent/custom/action/` 创建新的 Python 文件
2. 使用 `@AgentServer.custom_action("动作名")` 装饰器注册
3. 在 `agent/main.py` 中导入新模块：
   ```python
   import agent.custom.action.your_new_action
   ```
4. 在 Pipeline JSON 中引用：
   ```json
   {
     "action": "CustomAction",
     "custom_action": "动作名",
     "custom_action_param": "{\"key\": \"value\"}"
   }
   ```

### 日志调试

- 使用 `agent.utils.logger.custom_logger` 记录日志
- 日志文件位置：`debug/maa.log`
- 所有自定义动作都应包含详细的日志输出用于调试

### 任务循环模式

钓鱼等复杂任务使用"识别-等待-动作"循环模式：
1. 截图并识别目标区域
2. 在短时间窗口内持续监测状态变化
3. 检测到触发条件时执行动作
4. 循环直到任务完成或超时

参考 `agent/custom/action/custom_fishing.py` 中的实现模式。

## 依赖说明

- **MaaFramework**: 核心自动化框架（通过 `deps/` 子模块引入）
- **MaaFW**: Python 绑定库
- **Python 3.12**: 推荐版本
- **OCR 模型**: ppocr_v5（需手动下载）
