from typing import Annotated

from fastapi import APIRouter, File, Form, Query, UploadFile

from schemas.commonSchemas import ResponseCommon
from schemas.documentSchemas import (
    DocumentList_Pydantic,
    DocumentQuerySet,
    DocumentUpdate_Pydantic,
)
from services import documentServices


router = APIRouter(prefix='/knowledgeDocuments', tags=['知识库文档管理'])



@router.get("", response_model=ResponseCommon)
async def get_instance(data: Annotated[DocumentQuerySet, Query()]):
    instances = await documentServices.get_instances(data)
    return ResponseCommon.success(
        data=[DocumentList_Pydantic.model_validate(instance) for instance in instances]
    )


@router.post("", response_model=ResponseCommon)
async def create_instance(
    kb_id: Annotated[int, Form(ge=1)],
    file: Annotated[UploadFile, File()],
):
    try:
        instance = await documentServices.create_instance(kb_id, file)
    except ValueError as exc:
        return ResponseCommon.failed(msg=str(exc))

    return ResponseCommon.success(data=DocumentList_Pydantic.model_validate(instance))


# @router.put("", response_model=ResponseCommon)
async def update_instance(data: DocumentUpdate_Pydantic):
    try:
        instance = await documentServices.update_instance(data)
    except ValueError as exc:
        return ResponseCommon.failed(msg=str(exc))

    if not instance:
        return ResponseCommon.failed(msg="数据不存在", code=404)
    return ResponseCommon.success(data=DocumentList_Pydantic.model_validate(instance))


@router.delete("", response_model=ResponseCommon)
async def delete_instance(id: Annotated[int, Query(ge=1)]):
    instance = await documentServices.delete_instance(id)
    if not instance:
        return ResponseCommon.failed(msg="数据不存在", code=404)
    return ResponseCommon.success(data="删除成功")
