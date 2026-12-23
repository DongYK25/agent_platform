from fastapi import APIRouter

from api.v1 import userApi, workOrderApi
from api.v1 import roleApi
from api.v1 import knowledgeBaseApi
from api.v1 import documentApi
from api.v1 import kbchatApi

api_router = APIRouter()

api_router.include_router(userApi.router)
api_router.include_router(workOrderApi.router)
api_router.include_router(roleApi.router)
api_router.include_router(knowledgeBaseApi.router)
api_router.include_router(documentApi.router)
api_router.include_router(kbchatApi.router)
