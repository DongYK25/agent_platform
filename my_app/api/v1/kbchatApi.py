from fastapi import APIRouter, Query

from schemas.commonSchemas import ResponseCommon
from starlette.requests import Request
from agent.kbchat import chat_agent
router = APIRouter(prefix='/kbchat', tags=['知识库聊天助手'])


@router.get("", response_model=ResponseCommon)
async def chatapi(request: Request, user_input: str, session_uid: str):
    user_uid = request.state.token_data.get("uid")
    instances = await chat_agent(user_input, session_uid,user_uid=user_uid)
    return ResponseCommon.success(data=instances)