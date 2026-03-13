---
name: siliconflow-sensevoice-asr
description: 调用硅基流动 SenseVoice ASR 接口，将本地音频文件发送至 https://api.siliconflow.cn/v1/audio/transcriptions 并获取转写结果。用于需要统一的 API Key 读取优先级（入参 > .env > 系统环境变量）和简洁 Python 脚本封装时。
---

# Siliconflow SenseVoice ASR Skill

## 使用场景

- 当用户提到 **硅基流动 ASR / SenseVoice / 语音转文字 / 语音识别** 时。
- 需要通过 **统一的 Python 脚本** 调用 `https://api.siliconflow.cn/v1/audio/transcriptions` 接口。
- 需要使用 **三层优先级 API Key 策略**：函数入参 > `.env` 文件 > 系统环境变量。

## 目录结构（核心）

本 Skill 期望的目录结构：

```text
siliconflow-sensevoice-asr/
├── SKILL.MD
├── scripts/
│   ├── sensevoice_asr.py
│   ├── .env-example   # 示例文件，实际使用时请复制为 .env
│   └── .env           # 运行时实际使用的配置文件
└── references/
    └── reference.md   # 代码结构、执行原理、错误处理等详细说明
```

## API Key 读取规则

脚本中 API Key 的获取顺序为：

1. **函数入参 `api_key`**（如果显式传入，则最高优先级）。
2. **`scripts/.env` 文件** 中的 `SILICONFLOW_API_KEY`（可参考 `scripts/.env-example`）。
3. **系统环境变量** `SILICONFLOW_API_KEY`。

如果三层都没有获取到，将抛出异常提示缺少 API Key。

## 调用脚本的方式

### 作为 Python 模块调用

在需要调用 ASR 时，按以下方式使用：

```python
from scripts.sensevoice_asr import transcribe

result = transcribe("path/to/your/audio.mp3")
print(result)
```

如果希望显式传入 API Key（覆盖 `.env` 与环境变量）：

```python
result = transcribe("path/to/your/audio.mp3", api_key="your_api_key_here")
```

### 作为命令行工具调用

在项目根目录下执行（需已安装 `requests` 包）：

```bash
python scripts/sensevoice_asr.py path/to/your/audio.mp3
```

如果要从命令行直接传入 API Key（最高优先级）：

```bash
python scripts/sensevoice_asr.py path/to/your/audio.mp3 --api-key "your_api_key_here"
```

## 进一步的实现细节与错误排查（渐进式披露）

为保持本 Skill 简洁，关于以下内容请在**需要时再查阅**：

- **代码结构与执行原理**：如何解析 API Key、如何构造请求、整体调用流程等。
- **错误处理策略与常见问题**：包括 API Key 缺失、文件不存在、HTTP 非 2xx、响应非 JSON 等情况。

当：

- 需要修改/扩展脚本实现，或
- 在调用时遇到异常，需要更详细的排查思路，

请阅读 `references/reference.md` 中的详细说明。

