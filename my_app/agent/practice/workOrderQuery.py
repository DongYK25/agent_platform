import asyncio
from datetime import datetime
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from agent.baseConfig import AgentState, llm
from agent.asyncBaseCheckpointer import AsyncShortMemoryCheckpointer
from services.workOrderServices import query_work_orders_tool

tools = [query_work_orders_tool]
llm_with_tools = llm.bind_tools(tools)


class WorkOrderQueryState(AgentState):
    pass

async def query_work_order(state: WorkOrderQueryState) -> dict:
    query_params = WorkOrderQuerySet(**state["query_params"])
    instances = await workOrderServices.get_instances(query_params)
    # 将实例转换为字典列表
    response = llm.invoke(list(state["messages"]) + [HumanMessage(content=f"查询结果: {instances}")])
    return {"messages": [response]}

async def process(state: WorkOrderQueryState) -> dict:
    """模型决定是否调用工单查询工具；拿到工具结果后再次进入这里生成最终回答。"""
    system_prompt = SystemMessage(
        content=(
            "你是一个企业工单信息 AI 问答助手。"
            "需要工单数据时，调用 query_work_orders 工具查询，不要编造工单内容。"
            "如果用户询问与工单不相关问题，不要调用工具，直接提醒用户只咨询工单相关问题。"
            f"今天是 {datetime.now():%Y-%m-%d}。"
        )
    )
    response = await llm_with_tools.ainvoke([system_prompt] + list(state["messages"]))
    return {"messages": [response]}


def should_continue(state: WorkOrderQueryState) -> str:
    last_message = state["messages"][-1]
    return "continue" if last_message.tool_calls else "end"


def build_graph() -> StateGraph:
    graph = StateGraph(WorkOrderQueryState)

    ####节点####
    graph.add_node("process", process)
    graph.add_node("tools", ToolNode(tools=tools))

    ####边####
    graph.add_edge(START, "process")
    graph.add_conditional_edges(
        "process",
        should_continue,
        {
            "continue": "tools",  # 模型发起了工具调用
            "end": END,  # 模型直接给出了回答
        },
    )
    graph.add_edge("tools", "process")  # 把工具结果交回模型生成最终回答
    return graph


# 图只构建一次，模块导入时完成
ChatAgentGraph = build_graph()


async def chat_agent(user_input: str, session_uid: str, user_uid: str, user_id: int) -> str:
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

    session_uid = "61cc1d3b-d34deb56"
    user_uid = "d7f06fd9-f255-0482-1a2a721ce1"
    async with register_orm:
        for question in ["你知道世界上最大的城市吗", "帮我查一下我待处理的工单"]:
            print(111, datetime.now())
            ai_response = await chat_agent(question, session_uid, user_uid, user_id=1)
            print("AI:", ai_response)
            print(222, datetime.now())


if __name__ == "__main__":
    # Windows 下 psycopg 异步模式需要 SelectorEventLoop
    asyncio.run(main(), loop_factory=asyncio.SelectorEventLoop)
