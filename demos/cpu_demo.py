import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def cpu_task(n: int) -> int:
    return sum(i * i for i in range(n))

N = 8_000_000
JOBS = 8

if __name__ == "__main__":          # ← 这行是硬要求，见下面的坑
    t = time.perf_counter()
    [cpu_task(N) for _ in range(JOBS)]
    print(f"串行     {time.perf_counter()-t:.2f}")

    t = time.perf_counter()
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(cpu_task, [N] * JOBS))
    print(f"线程池4  {time.perf_counter()-t:.2f}")

    t = time.perf_counter()
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(cpu_task, [N] * JOBS))
    print(f"进程池4  {time.perf_counter()-t:.2f}")
