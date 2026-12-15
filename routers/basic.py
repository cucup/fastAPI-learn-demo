from fastapi import APIRouter, Path, Query, Depends
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

router = APIRouter(prefix="/basic",tags=["基础"])


class Item(BaseModel):
    name: str
    price: float

@router.get("")
async def get_basic():
    return "basic Page"


@router.get("/name/{id}")
async def get_number(id: int = Path(gt=1, lt=101, description="id的描述")):
    return {"id": id, "name": f"这是第{id}个回复"}


@router.get("/search")
def list_items(pageNo: int = Query(0, ge=0, le=10),
               pageSize: int = Query(1, ge=1, le=10)):
    return {"当前页": pageNo, "数量": pageSize}


@router.post("/items")
def create_item(item: Item):
    return {"item": item, "total": item.price * 1.1}


@router.post("/html_response", response_class=HTMLResponse)
def create_item_html(item: Item):
    return f"<h1>输入内容{item}</h1>"

async def common_param(
        pageNo: int = Query(0, ge=0, le=10),
        pageSize: int = Query(1, ge=1, le=10)):
    return {"pageNo": pageNo, "pageSize":pageSize}

@router.get("/search_by_param", summary="依赖注入测试", description="要传入两分页参数")
async def search_by_param(commons = Depends(common_param)):
    return commons

