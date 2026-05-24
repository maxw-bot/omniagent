"""AsyncOpenAI 客户端工厂 — 管理各模型的异步客户端实例。"""
from typing import Dict, List, Optional
import httpx
from openai import AsyncOpenAI
from app.config import MODELS


class ClientFactory:
    """创建并缓存 AsyncOpenAI 客户端。"""

    def __init__(self):
        self._clients: Dict[str, AsyncOpenAI] = {}

    def get_async_client(self, model_key: str) -> Optional[AsyncOpenAI]:
        if model_key in self._clients:
            return self._clients[model_key]

        cfg = MODELS.get(model_key)
        if not cfg:
            return None

        api_key = cfg["api_key"]
        if not api_key or api_key.startswith("sk-your-"):
            return None

        http_client = httpx.AsyncClient(trust_env=False, timeout=120.0)
        client = AsyncOpenAI(api_key=api_key, base_url=cfg["base_url"], http_client=http_client)
        self._clients[model_key] = client
        return client

    def get_model_name(self, model_key: str) -> str:
        cfg = MODELS.get(model_key)
        return cfg["name"] if cfg else "unknown"

    def is_available(self, model_key: str) -> bool:
        cfg = MODELS.get(model_key)
        if not cfg:
            return False
        api_key = cfg["api_key"]
        return bool(api_key and not api_key.startswith("sk-your-"))

    def available_models(self) -> List[str]:
        return [k for k in MODELS if self.is_available(k)]

    def all_models_status(self) -> List[dict]:
        result = []
        for key, cfg in MODELS.items():
            result.append({
                "key": key,
                "name": cfg["name"],
                "provider": self._provider_name(key),
                "available": self.is_available(key),
                "cost_per_1k_input": cfg["cost_per_1k_input"],
                "cost_per_1k_output": cfg["cost_per_1k_output"],
                "strengths": cfg["strengths"],
                "max_tokens": cfg["max_tokens"],
            })
        return result

    def _provider_name(self, key: str) -> str:
        return {"deepseek": "DeepSeek", "gpt4o": "OpenAI", "claude": "Anthropic", "qwen": "Alibaba"}.get(key, key)
