from typing import Annotated

from fastapi import APIRouter, Query

from schemas.commonSchemas import ResponseCommon
from schemas.workOrderSchemas import (
    WorkOrderCreate_Pydantic,
    WorkOrderList_Pydantic,
    WorkOrderQuerySet,
    WorkOrderUpdate_Pydantic,
)
from services import workOrderServices
from fastapi import Request


router = APIRouter(prefix="/workOrders", tags=["工作订单管理"])


@router.get("", response_model=ResponseCommon)
async def get_instance(data: Annotated[WorkOrderQuerySet, Query()]):
    instances = await workOrderServices.get_instances(data)
    return ResponseCommon.success(
        data=[WorkOrderList_Pydantic.model_validate(instance) for instance in instances]
    )


@router.post("", response_model=ResponseCommon)
async def create_instance(request: Request, data: WorkOrderCreate_Pydantic):
    try:
        user_id = request.state.token_data.get("id")
        instance = await workOrderServices.create_instance(data, user_id)
    except ValueError as exc:
        return ResponseCommon.failed(msg=str(exc))

    return ResponseCommon.success(data=WorkOrderList_Pydantic.model_validate(instance))


@router.put("", response_model=ResponseCommon)
async def update_instance(data: WorkOrderUpdate_Pydantic):
    try:
        instance = await workOrderServices.update_instance(data)
    except ValueError as exc:
        return ResponseCommon.failed(msg=str(exc))

    if not instance:
        return ResponseCommon.failed(msg="数据不存在", code=404)
    return ResponseCommon.success(data=WorkOrderList_Pydantic.model_validate(instance))


@router.delete("", response_model=ResponseCommon)
async def delete_instance(id: Annotated[int, Query(ge=1)]):
    instance = await workOrderServices.delete_instance(id)
    if not instance:
        return ResponseCommon.failed(msg="数据不存在", code=404)
    return ResponseCommon.success(data="删除成功")
