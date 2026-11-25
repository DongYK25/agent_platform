from datetime import datetime

from models import KnowledgeBase
from schemas.knowledgeBaseSchemas import (
    KnowledgeBaseCreate_Pydantic,
    KnowledgeBaseList_Pydantic,
    KnowledgeBaseQuerySet,
    KnowledgeBaseUpdate_Pydantic,
)


async def get_instances(data: KnowledgeBaseQuerySet):
    filters = data.model_dump(
        exclude={"page", "page_size", "is_deleted"},
        exclude_none=True,
    )
    query = KnowledgeBase.filter(is_deleted=False, **filters).order_by("id")

    if data.page is not None and data.page_size is not None:
        offset = (data.page - 1) * data.page_size
        query = query.offset(offset).limit(data.page_size)

    instances = await query.all()
    return [KnowledgeBaseList_Pydantic.model_validate(instance) for instance in instances]


async def create_instance(data: KnowledgeBaseCreate_Pydantic, user_id: int):
    instance = await KnowledgeBase.create(**data.model_dump(), user_id=user_id)
    return KnowledgeBaseList_Pydantic.model_validate(instance)


async def update_instance(data: KnowledgeBaseUpdate_Pydantic):
    instance = await KnowledgeBase.get_or_none(id=data.id, is_deleted=False)
    if not instance:
        return None

    instance.update_from_dict(data.model_dump(exclude={"id"}))
    await instance.save()
    return KnowledgeBaseList_Pydantic.model_validate(instance)


async def delete_instance(id: int):
    instance = await KnowledgeBase.get_or_none(id=id, is_deleted=False)
    if not instance:
        return None

    instance.is_deleted = True
    instance.deleted_at = datetime.now().astimezone()
    await instance.save(update_fields=["is_deleted", "deleted_at", "updated_at"])
    return instance
