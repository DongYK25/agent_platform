from datetime import datetime

from fastapi import UploadFile
from pydantic import BaseModel, Field, model_validator
from tortoise.contrib.pydantic import pydantic_model_creator

from models import Document


class DocumentQuerySet(BaseModel):
    id: int | None = Field(default=None, ge=1)
    kb_id: int | None = Field(default=None, ge=1)
    filename: str | None = None
    file_type: str | None = None
    file_path: str | None = None
    file_hash: str | None = None
    status: str | None = None
    error_message: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    deleted_at: datetime | None = None
    is_deleted: bool | None = None
    page: int | None = Field(default=None, ge=1, description="页码，从 1 开始")
    page_size: int | None = Field(
        default=None,
        ge=1,
        le=100,
        description="每页数量，最大 100",
    )

    @model_validator(mode="after")
    def validate_pagination(self) -> "DocumentQuerySet":
        if (self.page is None) != (self.page_size is None):
            raise ValueError("page 和 page_size 必须同时提供")
        return self


DocumentList_Pydantic = pydantic_model_creator(
    Document,
    name="DocumentList",
    exclude=(),
)
class DocumentCreate_Pydantic(BaseModel):
    kb_id: int = Field(ge=1)
    file: UploadFile = Field(description="文档文件")
# DocumentCreate_Pydantic = pydantic_model_creator(
#     Document,
#     name="DocumentCreate",
#     exclude_readonly=True,
#     exclude=("deleted_at", "is_deleted"),
# )

DocumentUpdate_Pydantic = pydantic_model_creator(
    Document,
    name="DocumentUpdate",
    exclude_readonly=False,
    exclude=(
        "deleted_at",
        "is_deleted",
        "created_at",
        "updated_at",
    ),
)
