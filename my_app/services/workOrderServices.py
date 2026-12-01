import json
from datetime import datetime
from typing import Annotated, Literal

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from models.work_order import WorkOrder
from schemas.workOrderSchemas import (
    WorkOrderCreate_Pydantic,
    WorkOrderList_Pydantic,
    WorkOrderQuerySet,
    WorkOrderUpdate_Pydantic,
)


async def get_instances(data: WorkOrderQuerySet):
    filters = data.model_dump(
        exclude={"page", "page_size"},
        exclude_none=True, ### 排除 None 值，避免查询时包含 NULL 值
    )
    query = WorkOrder.filter(is_deleted=False, **filters).order_by("id")

    if data.page is not None and data.page_size is not None:
        offset = (data.page - 1) * data.page_size
        query = query.offset(offset).limit(data.page_size)

    instances = await query.all()
    return [WorkOrderList_Pydantic.model_validate(instance) for instance in instances]


AGENT_MAX_PAGE_SIZE = 20


@tool("query_work_orders", parse_docstring=True)
async def query_work_orders_tool(
    user_id: Annotated[int | None, InjectedState("user_id")],
    status: Literal["pending", "finished", "canceled"] | None = None,
    priority: Literal["low", "medium", "high"] | None = None,
    page: int = 1,
    page_size: int = 10,
) -> str:
    """查询当前用户创建的工单列表。

    Args:
        status: 工单状态，pending=待处理，finished=已完成，canceled=已取消；不限则不传。
        priority: 优先级，low/medium/high；不限则不传。
        page: 页码，从 1 开始。
        page_size: 每页数量，最大 20。
    """
    # user_id 由 InjectedState 从图状态注入，不暴露给模型，模型无法伪造。
    if user_id is None:
        return "无法确认当前用户身份，拒绝查询。"

    params = WorkOrderQuerySet(
        status=status,
        priority=priority,
        creator_id=user_id,
        page=max(page, 1),
        page_size=min(max(page_size, 1), AGENT_MAX_PAGE_SIZE),
    )
    instances = await get_instances(params)
    if not instances:
        return "没有查询到符合条件的工单。"
    # 返回 JSON 字符串；直接返回 dict 列表会被 ToolMessage 当成内容块解析
    return json.dumps(
        [instance.model_dump(mode="json") for instance in instances],
        ensure_ascii=False,
    )


async def create_instance(data: WorkOrderCreate_Pydantic, user_id: int):
    instance = await WorkOrder.create(**data.model_dump(), creator_id=user_id)
    return WorkOrderList_Pydantic.model_validate(instance)



async def update_instance(data: WorkOrderUpdate_Pydantic):
    instance = await WorkOrder.get_or_none(id=data.id, is_deleted=False)
    if not instance:
        return None
    instance.update_from_dict(data.model_dump(exclude={"id"}))
    await instance.save()
    return WorkOrderList_Pydantic.model_validate(instance)


async def delete_instance(id: int):
    instance = await WorkOrder.get_or_none(id=id, is_deleted=False)
    if not instance:
        return None

    instance.is_deleted = True
    instance.deleted_at = datetime.now().astimezone()
    await instance.save(update_fields=["is_deleted", "deleted_at", "updated_at"])
    return instance
