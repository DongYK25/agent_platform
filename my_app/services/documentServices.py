from datetime import datetime

from models import Document
from schemas.documentSchemas import (
    DocumentCreate_Pydantic,
    DocumentList_Pydantic,
    DocumentQuerySet,
    DocumentUpdate_Pydantic,
)


async def get_instances(data: DocumentQuerySet):
    filters = data.model_dump(
        exclude={"page", "page_size", "is_deleted"},
        exclude_none=True,
    )
    query = Document.filter(is_deleted=False, **filters).order_by("id")

    if data.page is not None and data.page_size is not None:
        offset = (data.page - 1) * data.page_size
        query = query.offset(offset).limit(data.page_size)

    instances = await query.all()
    return [DocumentList_Pydantic.model_validate(instance) for instance in instances]


async def create_instance(data: DocumentCreate_Pydantic):
    instance = await Document.create(**data.model_dump())
    return DocumentList_Pydantic.model_validate(instance)


async def update_instance(data: DocumentUpdate_Pydantic):
    instance = await Document.get_or_none(id=data.id, is_deleted=False)
    if not instance:
        return None

    instance.update_from_dict(data.model_dump(exclude={"id"}))
    await instance.save()
    return DocumentList_Pydantic.model_validate(instance)


async def delete_instance(id: int):
    count = await Document.filter(id=id).delete()
    return count
