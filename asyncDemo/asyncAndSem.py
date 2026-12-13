import asyncio, time

async def fake_api(name, delay=1.0):
    await asyncio.sleep(delay)   # 只让出控制权，不占线程
    return name

async def main():
    t = time.perf_counter()
    for i in range(3):            # 串行：3 × 1s
        await fake_api(f"api{i}")
    print("串行", round(time.perf_counter() - t, 2))

    t = time.perf_counter()
    r = await asyncio.gather(*[fake_api(f"api{i}") for i in range(3)])
    print("并发", round(time.perf_counter() - t, 2), r)

asyncio.run(main())