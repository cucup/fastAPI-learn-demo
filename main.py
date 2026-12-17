from fastapi import FastAPI, Request,HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from routers import basic, user,chat
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="Demo")
app.include_router(basic.router)
app.include_router(user.router)
app.include_router(chat.router)

@app.middleware("http")
async def printLog(request, call_next):
    print("收到请求")
    response = await call_next(request)
    print("response")
    return response

@app.get("/")
def read_root():
    return {"hello": "world and hello coke"}


@app.exception_handler(RequestValidationError)
async def on_validation_error(request: Request, exc: RequestValidationError):
    errors = [
        {"field": ".".join(str(x) for x in e["loc"][1:]),   # 去掉 body/query 前缀
         "reason": e["msg"],
         "type": e["type"]}
        for e in exc.errors()
    ]
    return JSONResponse(
        status_code=400,
        content={"ok": False, "data": errors, "message": f"{len(errors)} 处校验失败"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
