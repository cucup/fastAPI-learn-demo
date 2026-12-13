import asyncio
from collections.abc import Iterable, AsyncIterable

from fastapi import APIRouter, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent
from pydantic import BaseModel

router = APIRouter(tags=["对话"])

class User(BaseModel):
    name: str
    description: str | None = None

users = [
    User(name="Plumbus", description="A multi-purpose household device."),
    User(name="Portal Gun", description="A portal opening device."),
    User(name="Meeseeks Box", description="A box that summons a Meeseeks."),
]

items = """
user: i need some info
role: so what?
user: give me something detail
role: ok,first xxx, second,xxxx, third,xxxx
"""

logs = [
        "2026-12-01 INFO  Application started",
        "2026-12-01 DEBUG Connected to database",
        "2026-12-01 WARN  High memory usage detected",
]

@router.get("/chat/stream", response_class=EventSourceResponse, summary="异步返回User")
async def chat_stream() -> AsyncIterable[User]:
    for user in users:
        yield user
        await asyncio.sleep(1)

@router.get("/chat/stream_no_annotation", response_class=EventSourceResponse, summary="无注解返回user")
async def chat_stream_no_annotation():
    for user in users:
        yield user
        await asyncio.sleep(1)

@router.get("/chat/logs_stream", response_class=EventSourceResponse, summary="raw_data返回")
async def stream_logs() -> AsyncIterable[ServerSentEvent]:
    for log_line in logs:
        yield ServerSentEvent(raw_data=log_line)
        await asyncio.sleep(1)

@router.get("/chat/typewriter", response_class=EventSourceResponse)
async def typewriter(
    request: Request,
    printer_str: str = "流式输出，一个字一个字地出现; 模拟这是LLM输出的一大段结果， 看看这些结果是否会挨个慢慢输出",
):
    sent = 0
    try:
        for ch in printer_str:
            if await request.is_disconnected():
                print(f"[typewriter] 客户端断开，已发 {sent} 帧，主动停止")
                return
            yield ServerSentEvent(raw_data=ch)
            sent += len(ch)
            await asyncio.sleep(0.3)
        yield ServerSentEvent(raw_data="[DONE]")
    finally:
        print(f"[typewriter] 生成器结束，共发 {sent} 帧")