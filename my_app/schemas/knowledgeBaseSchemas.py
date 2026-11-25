from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator
from tortoise.contrib.pydantic import pydantic_model_creator

from models import KnowledgeBase


class KnowledgeBaseQuerySet(BaseModel):
    id: int | None = Field(default=None, ge=1)
    user_id: int | None = None
    name: str | None = None
    description: str | None = None
    embedding_model: str | None = None
    vector_dimension: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    page: int | None = Field(default=None, ge=1, description="页码，从 1 开始")
    page_size: int | None = Field(
        default=None,
        ge=1,
        le=100,
        description="每页数量，最大 100",
    )

    @model_validator(mode="after")
    def validate_pagination(self) -> "KnowledgeBaseQuerySet":
        if (self.page is None) != (self.page_size is None):
            raise ValueError("page 和 page_size 必须同时提供")
        return self


KnowledgeBaseList_Pydantic = pydantic_model_creator(
    KnowledgeBase,
    name="KnowledgeBaseList",
    exclude=(),
)

KnowledgeBaseCreate_Pydantic = pydantic_model_creator(
    KnowledgeBase,
    name="KnowledgeBaseCreate",
    exclude_readonly=True,
    exclude=("user_id", "deleted_at", "is_deleted", "embedding_model", "vector_dimension"),
    # 请求体中多余的字段直接忽略，不报 422
    model_config=ConfigDict(extra="ignore"),
)

KnowledgeBaseUpdate_Pydantic = pydantic_model_creator(
    KnowledgeBase,
    name="KnowledgeBaseUpdate",
    exclude_readonly=False,
    exclude=(
        "user_id",
        "embedding_model",
        "vector_dimension",
        "deleted_at",
        "is_deleted",
        "created_at",
        "updated_at",
    ),
)
