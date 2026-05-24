"""SSE 流式响应工具。"""
import json
from typing import Any, AsyncGenerator


def sse_event(event: str, data: Any) -> str:
    """格式化为 SSE 事件字符串。"""
    payload = json.dumps(data, ensure_ascii=False)
    return f"event: {event}\ndata: {payload}\n\n"


async def sse_generator(events: AsyncGenerator) -> AsyncGenerator[str, None]:
    """包装事件生成器为标准 SSE 格式。"""
    async for event_name, data in events:
        yield sse_event(event_name, data)
