import json
from typing import Any

from tortoise import fields, models


class KnowledgeBase(models.Model):
    """知识库主表"""

    id = fields.IntField(primary_key=True)
    user_id = fields.IntField()
    name = fields.CharField(max_length=100)
    description = fields.TextField(null=True)
    embedding_model = fields.CharField(
        max_length=255,
        default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    )
    vector_dimension = fields.SmallIntField(default=384)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True)
    is_deleted = fields.BooleanField(default=False)
    # documents: fields.ReverseRelation["Document"]

    class Meta:
        schema = "agent"
        table = "knowledge_bases"
        unique_together = (("user_id", "name"),)


class Document(models.Model):
    """原始文档表"""

    id = fields.IntField(primary_key=True)
    # kb: fields.ForeignKeyRelation[KnowledgeBase] = fields.ForeignKeyField(
    #     "models.KnowledgeBase",
    #     related_name="documents",
    #     on_delete=fields.CASCADE,
    #     source_field="kb_id",
    # )
    kb_id = fields.IntField()
    filename = fields.CharField(max_length=255)
    file_type = fields.CharField(max_length=10)
    file_path = fields.TextField()
    file_hash = fields.CharField(max_length=64)
    # pending / processing / completed / failed
    status = fields.CharField(max_length=20, default="pending")
    error_message = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True)
    is_deleted = fields.BooleanField(default=False)

    class Meta:
        schema = "agent"
        table = "documents"
        unique_together = (("kb_id", "file_hash"),)

##uv run python gen/generate_crud.py --model KnowledgeBase --prefix /knowledgeBases --tag "知识库管理"
##uv run python gen/generate_crud.py --model Document --prefix /knowledgeDocuments --tag "知识库文档管理"
