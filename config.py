import os
from dotenv import load_dotenv

load_dotenv()

# Model configurations
MODELS = {
    "deepseek": {
        "name": "deepseek-chat",
        "api_key": os.getenv("DEEPSEEK_API_KEY", ""),
        "base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        "cost_per_1k_input": 0.00014,
        "cost_per_1k_output": 0.00028,
        "strengths": ["fast", "cheap", "coding", "chinese"],
        "max_tokens": 4096,
    },
    "gpt4o": {
        "name": "gpt-4o",
        "api_key": os.getenv("OPENAI_API_KEY", ""),
        "base_url": "https://api.openai.com/v1",
        "cost_per_1k_input": 0.0025,
        "cost_per_1k_output": 0.01,
        "strengths": ["creative", "multimodal", "reasoning"],
        "max_tokens": 4096,
    },
    "claude": {
        "name": "claude-3-5-sonnet-20241022",
        "api_key": os.getenv("ANTHROPIC_API_KEY", ""),
        "base_url": "https://api.anthropic.com/v1",
        "cost_per_1k_input": 0.003,
        "cost_per_1k_output": 0.015,
        "strengths": ["deep_reasoning", "long_context", "safety"],
        "max_tokens": 4096,
    },
    "qwen": {
        "name": "qwen-plus",
        "api_key": os.getenv("QWEN_API_KEY", ""),
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "cost_per_1k_input": 0.0008,
        "cost_per_1k_output": 0.002,
        "strengths": ["chinese", "knowledge", "instruction_following"],
        "max_tokens": 4096,
    },
}
