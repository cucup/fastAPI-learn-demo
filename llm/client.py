from dataclasses import dataclass
import os
from openai import AsyncOpenAI
from functools import lru_cache

@dataclass(frozen=True)
class Provider:
    name: str
    key_env: str
    base_env: str
    model_env: str

REGISTRY: dict[str, Provider] = {
    "doubao":   Provider("doubao",   "ARK_API_KEY",       "ARK_BASE_URL",       "ARK_MODEL"),
    "deepseek": Provider("deepseek", "DEEPSEEK_API_KEY",  "DEEPSEEK_BASE_URL",  "DEEPSEEK_MODEL"),
    "qwen":     Provider("qwen",     "DASHSCOPE_API_KEY", "DASHSCOPE_BASE_URL", "DASHSCOPE_MODEL"),
}

@lru_cache(maxsize=None)
def get_async_openai(name:str) -> tuple[AsyncOpenAI, str]:
    if name not in REGISTRY:
        raise ValueError("配置错误， 不支持的供应商")
    if not name:
        raise ValueError(f"不支持的供应商: {name}，可选 {list(REGISTRY)}")


    base_url = os.getenv(REGISTRY[name].base_env)
    api_key = os.getenv(REGISTRY[name].key_env)
    model = os.getenv(REGISTRY[name].model_env)

    if not base_url or not api_key or not model:
        raise RuntimeError(f"缺少环境变量， 请检查 {REGISTRY[name]}, {REGISTRY[name]}, {REGISTRY[name]}")

    return AsyncOpenAI(base_url=base_url, api_key=api_key), model
