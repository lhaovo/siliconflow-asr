import os
import argparse
from typing import Optional, Any, Dict

import requests


SILICONFLOW_API_KEY_ENV = "SILICONFLOW_API_KEY"
DEFAULT_MODEL = "FunAudioLLM/SenseVoiceSmall"
API_URL = "https://api.siliconflow.cn/v1/audio/transcriptions"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_api_key_from_env_file(env_path: Optional[str] = None) -> Optional[str]:
    """
    从 .env 文件中读取 SILICONFLOW_API_KEY。
    格式示例：
        SILICONFLOW_API_KEY=your_api_key_here
    """
    if env_path is None:
        env_path = os.path.join(SCRIPT_DIR, ".env")

    if not os.path.exists(env_path):
        return None

    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith(f"{SILICONFLOW_API_KEY_ENV}="):
                    return line.split("=", 1)[1].strip()
    except OSError:
        return None

    return None


def _resolve_api_key(passed_in_key: Optional[str] = None) -> str:
    """
    API Key 优先级：
    1. 调用方显式传入的 passed_in_key
    2. scripts 目录下的 .env 文件中的 SILICONFLOW_API_KEY
    3. 系统环境变量 SILICONFLOW_API_KEY
    """
    if passed_in_key:
        return passed_in_key

    key_from_env_file = _load_api_key_from_env_file()
    if key_from_env_file:
        return key_from_env_file

    key_from_os_env = os.environ.get(SILICONFLOW_API_KEY_ENV)
    if key_from_os_env:
        return key_from_os_env

    raise RuntimeError(
        "SILICONFLOW_API_KEY 未配置："
        "请在调用函数时传入 api_key，或在 .env 中设置 "
        "SILICONFLOW_API_KEY，或在系统环境变量中配置 SILICONFLOW_API_KEY。"
    )


def transcribe(
    file_path: str,
    api_key: Optional[str] = None,
    model: str = DEFAULT_MODEL,
    timeout: int = 60,
) -> Dict[str, Any]:
    """
    调用硅基流动 SenseVoice ASR 接口，对本地音频文件进行转写。

    :param file_path: 本地音频文件路径
    :param api_key: 可选，显式传入的 API Key，优先级最高
    :param model: 使用的模型名称，默认 FunAudioLLM/SenseVoiceSmall
    :param timeout: 请求超时时间（秒）
    :return: 返回 JSON 响应字典（response.json()）
    :raises RuntimeError: 当 API Key 缺失或 HTTP 请求失败时
    """
    resolved_key = _resolve_api_key(api_key)

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"音频文件不存在：{file_path}")

    headers = {
        "Authorization": f"Bearer {resolved_key}",
    }

    filename = os.path.basename(file_path)

    with open(file_path, "rb") as audio_file:
        files = {
            "file": (filename, audio_file),
            "model": (None, model),
        }

        response = requests.post(API_URL, headers=headers, files=files, timeout=timeout)

    if not response.ok:
        # 尽量给出可读错误信息
        msg = f"ASR 请求失败，HTTP {response.status_code}"
        try:
            err_json = response.json()
            msg += f": {err_json}"
        except ValueError:
            msg += f": {response.text}"
        raise RuntimeError(msg)

    try:
        return response.json()
    except ValueError as exc:
        raise RuntimeError(f"ASR 响应非 JSON 格式：{response.text}") from exc


def _build_cli() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="调用硅基流动 SenseVoice ASR 接口进行音频转写"
    )
    parser.add_argument(
        "file_path",
        help="待转写的音频文件路径，例如 path/to/audio.mp3",
    )
    parser.add_argument(
        "--api-key",
        dest="api_key",
        help="可选，显式传入的 API Key，优先级最高",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"可选，模型名称，默认 {DEFAULT_MODEL}",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=60,
        help="可选，请求超时时间（秒），默认 60",
    )
    return parser


def main() -> None:
    parser = _build_cli()
    args = parser.parse_args()

    result = transcribe(
        file_path=args.file_path,
        api_key=args.api_key,
        model=args.model,
        timeout=args.timeout,
    )

    # 直接打印 JSON 结果，方便在命令行中查看或被其他工具解析
    import json

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

