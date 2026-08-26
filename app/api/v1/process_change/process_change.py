from fastapi import APIRouter, Query
from typing import Optional

from app.controllers.process_change import process_change_main_controller, process_change_item_controller
from app.schemas.process_change import (
    ProcessChangeWithItemsCreate,
    ProcessChangeWithItemsUpdate,
)
from app.schemas.base import Success, Fail
from app.core.dependency import DependAuth
from app.log import logger

router = APIRouter()


@router.get("/list", summary="获取工艺变更主表列表", dependencies=[DependAuth])
async def list_main(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    change_no: Optional[str] = Query(None, description="变更单编号"),
    process_name: Optional[str] = Query(None, description="流程名称"),
    initiator: Optional[str] = Query(None, description="发起人"),
    change_source: Optional[str] = Query(None, description="变更来源"),
    process_status: Optional[str] = Query(None, description="流程状态"),
):
    total, objs = await process_change_main_controller.list_main(
        page=page,
        page_size=page_size,
        change_no=change_no,
        process_name=process_name,
        initiator=initiator,
        change_source=change_source,
        process_status=process_status,
    )
    return Success(data={
        "items": objs,
        "total": total,
        "page": page,
        "page_size": page_size,
    })


@router.get("/detail/{change_id}", summary="获取工艺变更详情（主表+明细）", dependencies=[DependAuth])
async def get_detail(change_id: int):
    data = await process_change_main_controller.get_with_items(change_id)
    if not data:
        return Fail(msg="工艺变更单不存在")
    return Success(data=data)


@router.post("/create", summary="创建工艺变更（主表+明细）", dependencies=[DependAuth])
async def create_with_items(payload: ProcessChangeWithItemsCreate):
    # 校验 change_no 唯一性
    if payload.main.change_no:
        existing = await process_change_main_controller.get_by_change_no(payload.main.change_no)
        if existing:
            return Fail(msg="变更单编号已存在")
    main_data = payload.main.model_dump()
    items_data = [it.model_dump(exclude={'change_id'}) for it in payload.items]
    data = await process_change_main_controller.create_with_items(main_data, items_data)
    logger.info(f"创建工艺变更: {data.get('main', {}).get('change_no') or data.get('main', {}).get('change_id')}")
    return Success(data=data)


@router.post("/update", summary="更新工艺变更（主表+明细整体替换）", dependencies=[DependAuth])
async def update_with_items(change_id: int, payload: ProcessChangeWithItemsUpdate):
    main_data = payload.main.model_dump(exclude_unset=True)
    items_data = [it.model_dump(exclude={'change_id'}) for it in payload.items]
    data = await process_change_main_controller.update_with_items(change_id, main_data, items_data)
    if not data:
        return Fail(msg="工艺变更单不存在")
    logger.info(f"更新工艺变更: change_id={change_id}")
    return Success(data=data)


@router.delete("/delete", summary="删除工艺变更（级联删除明细）", dependencies=[DependAuth])
async def delete_with_items(change_id: int):
    ok = await process_change_main_controller.delete_with_items(change_id)
    if not ok:
        return Fail(msg="工艺变更单不存在")
    logger.info(f"删除工艺变更: change_id={change_id}")
    return Success(msg="删除成功")


@router.get("/items/{change_id}", summary="获取变更单明细列表", dependencies=[DependAuth])
async def list_items(change_id: int):
    items = await process_change_item_controller.list_by_change(change_id)
    return Success(data=items)
