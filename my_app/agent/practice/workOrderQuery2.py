import asyncio
from datetime import datetime
from typing import Literal
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel, Field
from agent.baseConfig import AgentState, llm
from agent.asyncBaseCheckpointer import AsyncShortMemoryCheckpointer
from schemas.workOrderSchemas import WorkOrderList_Pydantic, WorkOrderQuerySet
from services import workOrderServices

# 与 workOrderQuery.py 的区别：
# - workOrderQuery.py：模型通过 tool calling 自己决定是否、何时、用什么参数调用工具（ToolNode 执行）。
# - 本文件：流程固定。模型只负责把问题解析成查询参数（结构化输出），
#   由节点代码直接 await 后端的 get_instances，后端不需要任何 @tool。


class WorkOrderIntent(BaseModel):
    """给模型看的参数模型。只暴露允许模型填写的字段，creator_id、is_deleted 等不交给模型。"""

    related: bool = Field(description="用户问题是否与工单查询相关")
    status: Literal["pending", "finished", "canceled"] | None = Field(
        default=None, description="工单状态，pending=待处理，finished=已完成，canceled=已取消；不限则为空"
    )
    priority: Literal["low", "medium", "high"] | None = Field(default=None, description="优先级；不限则为空")
    page: int = Field(default=1, ge=1, description="页码，从 1 开始")
    page_size: int = Field(default=10, ge=1, le=20, description="每页数量，最大 20")


class WorkOrderQueryState(AgentState):
    # 存 dict 而不是 Pydantic 对象，方便 PostgresSaver 序列化
    query_params: dict | None


async def process(state: WorkOrderQueryState) -> dict:
    """第一步：让模型把用户问题解析成查询参数。"""
    system_prompt = SystemMessage(
        content=(
            "你是一个企业工单信息 AI 问答助手，负责把用户问题解析成工单查询条件。"
            "如果用户问题与工单无关，related 设为 false。"
            f"今天是 {datetime.now():%Y-%m-%d}。"
        )
    )
    intent = await llm.with_structured_output(WorkOrderIntent).ainvoke(
        [system_prompt] + list(state["messages"])
    )
    if not intent.related:
        # 无关问题直接回复，不进入查询节点
        return {
            "query_params": None,
            "messages": [AIMessage(content="我只能回答工单相关的问题，请咨询与工单有关的内容。")],
        }
    return {"query_params": intent.model_dump(exclude={"related"})}


def should_query(state: WorkOrderQueryState) -> str:
    return "query" if state.get("query_params") else "end"


async def query_work_order(state: WorkOrderQueryState) -> dict:
    """第二步：代码直接调用后端方法，再让模型根据结果组织回答。"""
    # 把模型给的参数转换成后端的 WorkOrderQuerySet；creator_id 来自 state（登录用户），不来自模型
    params = WorkOrderQuerySet(**state["query_params"], creator_id=state["user_id"])
    instances = await workOrderServices.get_instances(params)
    result = [WorkOrderList_Pydantic.model_validate(instance).model_dump(mode="json") for instance in instances]

    response = await llm.ainvoke(
        list(state["messages"])
        + [SystemMessage(content=f"工单查询结果: {result}。请根据结果回答用户，不要编造结果中没有的工单。")]
    )
    return {"messages": [response]}


def build_graph() -> StateGraph:
    graph = StateGraph(WorkOrderQueryState)

    ####节点####
    graph.add_node("process", process)
    graph.add_node("query_work_order", query_work_order)

    ####边####
    graph.add_edge(START, "process")
    graph.add_conditional_edges(
        "process",
        should_query,
        {
            "query": "query_work_order",  # 与工单相关，执行查询
            "end": END,  # 无关问题，process 已经给出回复
        },
    )
    graph.add_edge("query_work_order", END)
    return graph


# 图只构建一次，模块导入时完成
ChatAgentGraph = build_graph()


async def chat_agent_workOrder(user_input: str, session_uid: str, user_uid: str, user_id: int) -> str:
    """与智能体进行对话。user_id 应来自登录 token（如 request.state.token_data["id"]）。"""
    memory = AsyncShortMemoryCheckpointer(graph=ChatAgentGraph)
    return await memory.chat(
        user_input,
        session_uid=session_uid,
        user_uid=user_uid,
        user_id=user_id,
    )


async def main() -> None:
    # 在 FastAPI 中 ORM 由 main.py 的 lifespan 初始化；单独运行脚本时在这里初始化一次
    from core.database import register_orm

    session_uid = "61cc1d3b-d34deb57"
    user_uid = "d7f06fd9-f255-0482-1a2a721ce1"
    async with register_orm:
        for question in ["你知道世界上最大的城市吗", "帮我查一下我待处理的工单"]:
            print(111, datetime.now())
            ai_response = await chat_agent_workOrder(question, session_uid, user_uid, user_id=1)
            print("AI:", ai_response)
            print(222, datetime.now())


if __name__ == "__main__":
    # Windows 下 psycopg 异步模式需要 SelectorEventLoop
    asyncio.run(main(), loop_factory=asyncio.SelectorEventLoop)
