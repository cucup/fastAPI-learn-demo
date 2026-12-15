import asyncio
import time
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health():
    return {"ok": True}

@app.get("/slow_block")
async def slow_block():
    time.sleep(3)          # 错误写法
    return {"ok": True}

@app.get("/slow_ok")
async def slow_ok():
    await asyncio.sleep(3) # 正确写法
    return {"ok": True}
