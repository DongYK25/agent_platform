import uuid
from datetime import datetime
from pathlib import Path

from agent.baseConfig import get_connection_info
from agent.asyncBaseRAG import ImportRAG
from core.config import settings

from models import Document,KnowledgeBase
from schemas.documentSchemas import (
    DocumentCreate_Pydantic,
    DocumentQuerySet,
    DocumentUpdate_Pydantic,
)
from fastapi import UploadFile

async def get_instances(data: DocumentQuerySet) -> list[Document]:
    filters = data.model_dump(
        exclude={"page", "page_size", "is_deleted"},
        exclude_none=True,
    )
    query = Document.filter(is_deleted=False, **filters).order_by("id")

    if data.page is not None and data.page_size is not None:
        offset = (data.page - 1) * data.page_size
        query = query.offset(offset).limit(data.page_size)

    return await query.all()


UPLOAD_DIR = Path(settings.UPLOAD_DIR)
async def create_instance(kb_id: int, file: UploadFile):
    ###检验知识库是否存在
    kb = await KnowledgeBase.get_or_none(id=kb_id, is_deleted=False)
    if not kb:
        raise ValueError(f"知识库 {kb_id} 不存在")
    
    # 每次上传放在独立子目录，保留原文件名，避免同名文件互相覆盖。
    save_path = UPLOAD_DIR / uuid.uuid4().hex / Path(file.filename).name
    save_path.parent.mkdir(parents=True, exist_ok=True)
    save_path.write_bytes(await file.read())

    rag = ImportRAG(conninfo=get_connection_info(), txt_path=save_path, kb_id=kb_id)
    # 异步版本：向量化在 asyncBaseRAG 内部放到线程执行，入库使用异步连接。
    document_id = await rag.ingest_text_file()

    instance = await Document.get(id=document_id)
    return instance


async def update_instance(data: DocumentUpdate_Pydantic) -> Document | None:
    instance = await Document.get_or_none(id=data.id, is_deleted=False)
    if not instance:
        return None

    instance.update_from_dict(data.model_dump(exclude={"id"}))
    await instance.save()
    return instance


async def delete_instance(id: int):
    count = await Document.filter(id=id).delete()
    return count
