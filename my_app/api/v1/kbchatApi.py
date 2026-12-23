from fastapi import APIRouter, Query

from schemas.commonSchemas import ResponseCommon
from starlette.requests import Request
from agent.practice.async_kbcaht import chat_agent
from agent.practice.workOrderQuery2 import chat_agent_workOrder
router = APIRouter(prefix='/kbchat', tags=['知识库聊天助手'])


@router.get("", response_model=ResponseCommon)
async def chatapi(request: Request, user_input: str, session_uid: str):
    user_uid = request.state.token_data.get("uid")
    instances = await chat_agent(user_input, session_uid,user_uid=user_uid)
    return ResponseCommon.success(data=instances)


@router.get("/workOrder", response_model=ResponseCommon)
async def chatapiworkOrder(request: Request, user_input: str, session_uid: str):
    user_uid = request.state.token_data.get("uid")
    user_id = request.state.token_data.get("id")
    instances = await chat_agent_workOrder(user_input, session_uid,user_uid=user_uid,user_id=user_id)
    return ResponseCommon.success(data=instances)