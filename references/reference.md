# Siliconflow SenseVoice ASR Skill 参考说明

本文件为该 Skill 的**实现细节参考**，包括代码结构、执行流程和错误处理策略。日常使用时只需参考根目录的 `SKILL.MD`，仅当需要排查问题或扩展功能时再阅读本文件及其他 reference。

## 一、代码结构

```text
siliconflow-sensevoice-asr/
├── SKILL.MD
├── scripts/
│   ├── sensevoice_asr.py
│   ├── .env-example
│   └── .env           # 使用时由 .env-example 拷贝/改名而来
└── references/
    └── reference.md   # 本文件，用于说明实现细节
```

### 1. `scripts/sensevoice_asr.py`

- 负责封装对 `https://api.siliconflow.cn/v1/audio/transcriptions` 的调用。
- 对外暴露的主要函数：
  - `transcribe(file_path: str, api_key: Optional[str] = None, model: str = DEFAULT_MODEL, timeout: int = 60) -> Dict[str, Any]`
- 可作为：
  - **Python 模块**导入使用；
  - **命令行工具**直接执行。

## 二、API Key 解析逻辑

所有 API Key 的解析都集中在 `_resolve_api_key` 和 `_load_api_key_from_env_file` 中。

### 1. `_resolve_api_key`

1. 如果调用方传入 `api_key` 参数，则直接使用。
2. 否则，调用 `_load_api_key_from_env_file()`，从 `scripts/.env` 中读取 `SILICONFLOW_API_KEY`。
3. 如果仍然为空，则读取系统环境变量 `SILICONFLOW_API_KEY`。
4. 若以上三步都未获取到有效值，则抛出 `RuntimeError`，提示用户配置 API Key。

### 2. `_load_api_key_from_env_file`

- 默认会从脚本同级目录的 `.env` 加载，即 `scripts/.env`。
- `.env` 示例可参考 `scripts/.env-example`：

```env
SILICONFLOW_API_KEY=xxxxxxx
```

## 三、执行流程（transcribe）

1. 解析 API Key（见上文）。
2. 检查 `file_path` 是否存在，不存在时抛出 `FileNotFoundError`。
3. 准备请求头：
   - `Authorization: Bearer <resolved_key>`。
4. 打开音频文件，以 `files` 形式构造请求体：
   - `file`: `(文件名, 二进制文件对象)`
   - `model`: `(None, "FunAudioLLM/SenseVoiceSmall")`（或用户传入的模型）。
5. 使用 `requests.post` 将请求发送到 `https://api.siliconflow.cn/v1/audio/transcriptions`。
6. 若返回状态码非 2xx，则作为错误处理（详见错误处理部分）。
7. 尝试 `response.json()`，将 JSON 结果返回给调用方。

## 四、错误处理策略概览

详细错误类型与建议处理方式见 `errors.md`（如果存在）；下面是概览：

1. **配置类错误**：
   - 未找到 API Key 时，抛 `RuntimeError`，提示优先级和配置方式。
2. **文件类错误**：
   - 音频文件路径不存在时，抛 `FileNotFoundError`。
3. **网络/服务端错误**：
   - `response.ok` 为 `False` 时，尝试解析 `response.json()`，并将内容拼接到错误消息中一并抛出。
4. **响应格式错误**：
   - 若响应体不是合法 JSON，抛 `RuntimeError`，并附带原始 `response.text`。

当你在使用 Skill 时遇到异常，可根据异常类型对照错误说明文档进行排查。若错误信息不够清晰，可以在此基础上补充或扩展错误参考文档。

