# fastapi-demo

一个 FastAPI 工程化练习项目：从零把「Python 环境管理 → Pydantic 校验 → 路由分层 → SSE 流式输出 → asyncio 并发 → Docker 打包」这条链路走通一遍，产出一个可以直接 `docker run` 起来的小服务。

不是教程式示例，所有结论都在本机实测过（数字见文末「实测记录」）。

## 技术栈

| 项 | 版本 / 说明 |
|---|---|
| Python | 3.12.16 |
| Web 框架 | FastAPI 0.166.0（`fastapi[standard]`）、Starlette 1.10.0 |
| 数据校验 | Pydantic 2.14.4（`BaseModel` / `Field` / `field_validator`） |
| 包管理 | uv（`pyproject.toml` + `uv.lock`，PyPI 走阿里云镜像） |
| 测试 | pytest 9.2.0（`TestClient`） |
| 打包 | Docker 多阶段构建，基础镜像 `python:3.12-slim`，镜像体积 268.9 MB |

## 目录结构

```
.
├── main.py              # 应用入口：挂 router + 日志中间件 + 全局校验异常处理器
├── routers/
│   ├── basic.py         # 基础路由（路径参数、查询参数、请求体、依赖注入）
│   ├── user.py          # 用户路由（Pydantic 输入模型 + 统一响应模型）
│   └── chat.py          # SSE 流式输出（4 个接口）
├── UserInfo.py          # 用户输入模型：手机号 / 日期自定义校验
├── commonResponse.py    # 统一响应模型 UserResponse 与构造方法
├── test_api.py          # 3 个接口级测试用例
├── demos/               # 独立实验脚本，与主服务无关（跑法见下文「demos 怎么跑」）
│   ├── asyncio_demo.py  # 串行 vs gather、wait_for 超时、Semaphore 限流
│   ├── cpu_demo.py      # CPU 密集：串行 / 线程池 / 进程池 对比
│   └── blocking_demo.py # 阻塞调用对事件循环的影响（旁路 /health 对照）
├── asyncDemo/           # 早期 asyncio 语法练习
├── documents/           # 笔记：Docker 常用命令
├── Dockerfile           # 多阶段构建 + 非 root 运行
├── .dockerignore
└── pyproject.toml / uv.lock
```

## 启动方式一：本地（uv）

需要 Python 3.12 和 [uv](https://docs.astral.sh/uv/)。

```bash
# 1. 装依赖（会按 uv.lock 精确还原，含 pytest 等 dev 依赖）
uv sync

# 2. 起服务
uv run uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

也可以直接 `uv run python main.py`，等价（脚本里就是 `uvicorn.run(..., reload=True)`）。

起来后：

- 根路径 <http://127.0.0.1:8000/> → `{"hello":"world and hello coke"}`
- 交互式文档 <http://127.0.0.1:8000/docs>（接口按「基础 / 用户 / 对话」三组分类）

## 启动方式二：Docker

```bash
docker build -t fastapi-demo:v1 .
docker run -d --name demo -p 8000:8000 fastapi-demo:v1

curl -s localhost:8000/
# {"hello":"world and hello coke"}

docker logs demo --tail 20
docker stop demo && docker rm demo
```

镜像特征：

- **多阶段构建**：builder 阶段用 `uv sync --frozen --no-dev` 把依赖装进 `.venv`，runtime 阶段只搬 `.venv`，不带 pip、不带 dev 依赖、不带构建缓存
- **非 root**：容器内以 `appuser`（uid 1000）运行
- **体积**：`docker image inspect fastapi-demo:v1 --format '{{.Size}}'` → 268.9 MB（单阶段 pip 直装版实测 316.4 MB）

## 接口一览

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/` | 根路径健康检查 |
| GET | `/basic` | 组内根路径，返回纯文本 `"basic Page"` |
| GET | `/basic/name/{id}` | 路径参数校验，`id` 限定 2–100 |
| GET | `/basic/search` | 查询参数校验，`pageNo` 0–10、`pageSize` 1–10 |
| POST | `/basic/items` | 请求体模型绑定，返回含税总价 |
| POST | `/basic/html_response` | 返回 HTML 而非 JSON |
| GET | `/basic/search_by_param` | `Depends` 依赖注入复用分页参数 |
| POST | `/user/user_info` | 用户信息校验，含手机号、日期自定义规则 |
| GET | `/chat/stream` | SSE：逐条推送 Pydantic 对象，1 帧/秒 |
| GET | `/chat/stream_no_annotation` | 同上，但路由无返回注解（对比序列化差异） |
| GET | `/chat/logs_stream` | SSE：`raw_data` 推送原始文本，不带 JSON 引号 |
| GET | `/chat/typewriter` | SSE：打字机效果，0.3s/字，结束补 `[DONE]` |

按组访问时注意尾斜杠：`/basic` 是 `@router.get("")` 注册的路径，访问 `/basic/` 会 **307** 重定向到 `/basic`（Starlette 的 `redirect_slashes` 行为）；如果路由改写成 `@router.get("/")`，注册路径就变成 `/basic/`，那时 307 的方向反过来。

### 统一错误格式

所有请求参数校验失败都由全局 `RequestValidationError` 处理器接管，统一返回 **400**：

请求体只传 `name`、`email: "bad"`、`mobile: "12345"` 时的真实响应：

```json
{
  "ok": false,
  "data": [
    {"field": "email", "reason": "value is not a valid email address: An email address must have an @-sign.", "type": "value_error"},
    {"field": "mobile", "reason": "Value error, 12345 不是合法的大陆手机号", "type": "value_error"},
    {"field": "query", "reason": "Field required", "type": "missing"}
  ],
  "message": "3 处校验失败"
}
```

`field` 已剥掉 `body` / `query` 前缀，一次请求里的多处错误会全部返回，不是只报第一个。

### SSE 接口怎么测

`curl` 加 `-N` 关掉缓冲，能直接看到逐帧输出：

```bash
curl -N http://127.0.0.1:8000/chat/typewriter
```

## 测试

```bash
uv run pytest test_api.py -v
```

3 个用例，覆盖根路径 200、`/user/user_info` 多字段校验聚合 400、`/basic/name/0` 路径参数越界 400。用的是 `TestClient`，不需要真起服务。

## demos 怎么跑

`demos/` 里是学习期的对照实验，跟主服务没有依赖关系：

```bash
# 纯脚本，直接跑（约 20s，逐行打印耗时）
uv run python demos/asyncio_demo.py
uv run python demos/cpu_demo.py          # 约 10s

# blocking_demo 本身是个 FastAPI app，要用 uvicorn 起，再对比旁路接口被卡多久
uv run uvicorn demos.blocking_demo:app --host 127.0.0.1 --port 8000
curl -s localhost:8000/slow_block &
sleep 0.3
curl -o /dev/null -w '%{time_total}s\n' localhost:8000/health
```

`/slow_block` 里是 `time.sleep(3)`，`/slow_ok` 里是 `await asyncio.sleep(3)`，两个各打一遍就能看出事件循环有没有被占住。

## 关键实现

**校验放模型层，不散在路由里。** `UserInfo` 用 `Field(ge/le)` 表达取值范围，跨字段或格式化规则用 `@field_validator`：手机号用 `1[3-9]\d{9}` 全匹配，`purchase_date` 限定在 1970-01-01 至今天。校验失败由框架抛 `RequestValidationError`，全局处理器再统一收口，路由函数里看不到一行 `if not ...: raise`。

**路由分层。** `main.py` 只负责挂载 router、注册中间件和异常处理器；业务按领域拆到 `routers/` 下，各自带 `prefix` 和 `tags`，`/docs` 里自然就分好组了。

**SSE 用框架原生能力，不手拼 `StreamingResponse`。** 路由声明 `response_class=EventSourceResponse`，函数体直接 `yield` 对象或 `ServerSentEvent` 即可：

- `yield` Pydantic 对象时，框架统一做 JSON 序列化，字符串会变成 `data: "字"`（带引号）
- 要纯文本（打字机效果必须这样），用 `ServerSentEvent(raw_data=...)`
- 有没有返回注解，序列化结果不一样：`-> AsyncIterable[User]` 走紧凑格式（`{"name":"Plumbus"}`），不加注解走 `json.dumps` 默认分隔符（`{"name": "Plumbus"}`，冒号后带空格）

**并发用 `asyncio`，不阻塞事件循环。** 见 `demos/`：`await asyncio.sleep()` 期间旁路接口仍可响应，`time.sleep()` 会把整个事件循环卡住；IO 密集用 `asyncio.gather` 并发，`Semaphore` 控制同时在飞的任务数；CPU 密集走 `ProcessPoolExecutor`。

**Docker 里必须显式绑 `0.0.0.0`。** 容器内 `uvicorn.run(host="127.0.0.1")` 绑的是容器回环，宿主机 `-p 8000:8000` 打不通（实测 curl 返回 000）。所以 `CMD` 写成 `uvicorn main:app --host 0.0.0.0 --port 8000`，不走 `python main.py`。

## 实测记录

单机 Apple Silicon / macOS / Python 3.12.16 上跑出来的数字，随机器负载会有小幅波动：

| 场景 | 结果 |
|---|---|
| 串行调用 3 个 1s 任务 | 3.00 s |
| `asyncio.gather` 并发同上 | 1.00 s |
| `Semaphore(2)` 跑 5 个任务 | 3.00 s（3 波） |
| `Semaphore(5)` 跑 5 个任务 | 1.00 s（1 波） |
| `Semaphore(2)` 里写 `time.sleep(1)` | 5.02 s（名额没用，退化成串行） |
| 路由里 `time.sleep(3)`，旁路 `/health` | 被卡 2.65 s |
| 换成 `await asyncio.sleep(3)` | 0.002 s |
| CPU 密集任务：串行 / 线程池 4 / 进程池 4 | 3.04 s / 3.00 s / 0.90 s |
| 镜像体积：多阶段 uv 版 | 268.9 MB |
| 镜像体积：单阶段 pip 直装版（对照实验） | 316.4 MB |
| 容器内 `CMD python main.py`（绑 127.0.0.1） | 宿主机访问失败 |

## 已知问题与后续

- `commonResponse.UserResponse.data` 目前是 `object`，等于放弃响应体校验，后续收紧成明确类型
- 日志中间件用 `print`，且 `call_next` 在响应头就绪时就返回，流式接口的耗时算不准；后续换 `logging` 并改用事件钩子
- 项目内模块平铺在根目录（`import UserInfo` 依赖运行目录），后续按包结构收进 `app/` 并改成包内相对导入
- `demos/` 里的脚本是学习期实验代码，不是生产代码
