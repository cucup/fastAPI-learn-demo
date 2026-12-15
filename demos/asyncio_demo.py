import asyncio
import time


async def fake_api(name: str) -> str:
    await asyncio.sleep(1)
    print(f"{name} done")
    return f"{name} done"

# 串行方法， 虽然用了asyncio.sleep，但是还是一个个字读下去
async def serial() -> float:
    t0 = time.perf_counter()
    for n in "ABC":
        await fake_api(n)          # 逐个等，串行
    return time.perf_counter() - t0

async def concurrent() -> float:
    t0 = time.perf_counter()
    # 这里创建任务， 用任务去包裹fake_api调用
    # 用 asyncio.gather 一次性并发发起 3 个 fake_api
    await asyncio.gather(*(fake_api(f"{n}") for n in "ABC"))
    return time.perf_counter() - t0

async def slow_job(tag: str) -> str:
    t0 = time.perf_counter()
    print(f"{time.perf_counter()-t0:.2f}s [{tag}] 开始")
    try:
        await asyncio.sleep(5)
    except asyncio.CancelledError:
        print(f"{time.perf_counter()-t0:.2f}s [{tag}] 收到 CancelledError，清理后重抛")
        raise
    finally:
        print(f"{time.perf_counter()-t0:.2f}s [{tag}] finally 收尾")
    print(f"{time.perf_counter()-t0:.2f}s [{tag}] 正常结束")
    return tag

# async with sem 包住，进来打印 "开始"，sleep(1)，打印 "结束"
async def sem_job(name: str, sem: asyncio.Semaphore, t0: float):
    async with sem:
        print(f"{time.perf_counter()-t0:.2f}s [{name}] 开始")
        await asyncio.sleep(1)
        print(f"{time.perf_counter()-t0:.2f}s [{name}] 结束")

async def sem_job_blocking(name: str, sem: asyncio.Semaphore, t0: float):
    async with sem:
        print(f"{time.perf_counter()-t0:.2f}s [{name}] 开始")
        time.sleep(1)                      # ← 唯一区别
        print(f"{time.perf_counter()-t0:.2f}s [{name}] 结束")



async def main():
    print("串行  ", round(await serial(), 2))
    print("并发  ", round(await concurrent(), 2))

    try:
        await asyncio.wait_for(slow_job("任务中途被打断"), timeout=2)
    except TimeoutError:
        print("超时异常")

    try:
        await asyncio.wait_for(slow_job("任务中途不会被打断"), timeout=6)
    except TimeoutError:
        print("超时异常")

    print("Semaphore = 2")
    sem = asyncio.Semaphore(2)
    t0 = time.perf_counter()
    await asyncio.gather(*(sem_job(f"job{i}", sem, t0) for i in range(5)))
    print(f"总耗时 {time.perf_counter() - t0:.2f}s")

    print("Semaphore = 5")
    sem = asyncio.Semaphore(5)
    t0 = time.perf_counter()
    await asyncio.gather(*(sem_job(f"job{i}", sem, t0) for i in range(5)))
    print(f"总耗时 {time.perf_counter() - t0:.2f}s")

    print("Semaphore = 2 + time.sleep（阻塞版）")
    sem = asyncio.Semaphore(2)
    t0 = time.perf_counter()
    await asyncio.gather(*(sem_job_blocking(f"job{i}", sem, t0) for i in range(5)))
    print(f"总耗时 {time.perf_counter() - t0:.2f}s")


asyncio.run(main())
