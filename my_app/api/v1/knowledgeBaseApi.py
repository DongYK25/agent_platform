from typing import Annotated

from fastapi import APIRouter, Query

from schemas.commonSchemas import ResponseCommon
from schemas.knowledgeBaseSchemas import (
    KnowledgeBaseCreate_Pydantic,
    KnowledgeBaseList_Pydantic,
    KnowledgeBaseQuerySet,
    KnowledgeBaseUpdate_Pydantic,
)
from services import knowledgeBaseServices
from starlette.requests import Request

router = APIRouter(prefix='/knowledgeBases', tags=['知识库管理'])


@router.get("", response_model=ResponseCommon)
async def get_instance(data: Annotated[KnowledgeBaseQuerySet, Query()]):
    instances = await knowledgeBaseServices.get_instances(data)
    return ResponseCommon.success(
        data=[KnowledgeBaseList_Pydantic.model_validate(instance) for instance in instances]
    )


@router.post("", response_model=ResponseCommon)
async def create_instance(request: Request, data: KnowledgeBaseCreate_Pydantic):
    try:
        user_id = request.state.token_data.get("id")
        instance = await knowledgeBaseServices.create_instance(data,user_id)
    except ValueError as exc:
        return ResponseCommon.failed(msg=str(exc))

    return ResponseCommon.success(data=KnowledgeBaseList_Pydantic.model_validate(instance))


@router.put("", response_model=ResponseCommon)
async def update_instance(data: KnowledgeBaseUpdate_Pydantic):
    try:
        instance = await knowledgeBaseServices.update_instance(data)
    except ValueError as exc:
        return ResponseCommon.failed(msg=str(exc))

    if not instance:
        return ResponseCommon.failed(msg="数据不存在", code=404)
    return ResponseCommon.success(data=KnowledgeBaseList_Pydantic.model_validate(instance))


@router.delete("", response_model=ResponseCommon)
async def delete_instance(id: Annotated[int, Query(ge=1)]):
    instance = await knowledgeBaseServices.delete_instance(id)
    if not instance:
        return ResponseCommon.failed(msg="数据不存在", code=404)
    return ResponseCommon.success(data="删除成功")
