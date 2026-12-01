import os
from pathlib import Path
from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage,AnyMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
# from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages
# from dotenv import load_dotenv
from langgraph.prebuilt import ToolNode
from psycopg.conninfo import make_conninfo
from core.config import settings
# load_dotenv(Path(__file__).resolve().parent / ".env")

class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    user_id: int | None = None
    role: str | None = None

llm = ChatOpenAI(
    model=settings.DEEPSEEK_MODEL,
    api_key=settings.DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com",
)

# EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
EMBEDDING_MODEL = r"D:\Users\paraphrase-multilingual-MiniLM-L12-v2"
VECTOR_DIMENSION = 384
# EMBEDDING_MODEL = "BAAI/bge-base-zh-v1.5"
# VECTOR_DIMENSION = 768
DB_SCHEMA = 'agent'

def get_connection_info() -> str:
    """读取数据库连接地址，并指定数据表所在的 schema。"""
    database_url = settings.DATABASE_URL
    return make_conninfo(
        database_url,
        options=f"-csearch_path={DB_SCHEMA}",
    )



def latest_question(state: AgentState) -> str:
    """获取本轮最新的用户问题。"""
    for message in reversed(state["messages"]):
        if isinstance(message, HumanMessage):
            content = message.content
            return content if isinstance(content, str) else str(content)
    raise ValueError("消息中没有用户问题") 

###

def build_graph_demo() -> StateGraph:
    @tool
    def test_tool():
        '''工具需要添加描述'''
        return "test_tool"
    tools = [test_tool]
    llm_with_tools = llm.bind_tools(tools)

    def process(state: AgentState) -> dict:
        """模型能看到 checkpointer 恢复出来的全部当前会话消息。"""
        system_prompt = SystemMessage(content=
            "你是一个ai对话助手，你可以使用工具查询天气信息，请根据用户的问题使用工具查询天气信息，并返回天气信息；如果用户没有提及城市，则使用默认城市山东青岛。"
        )
        response = llm_with_tools.invoke([system_prompt] + list(state["messages"]))
        return {"messages": [response]}

    def common_tool_should_continue(state: AgentState): 
        messages = state["messages"]
        last_message = messages[-1]
        if not last_message.tool_calls: 
            return "end"
        else:
            return "continue"
        
    graph = StateGraph(AgentState)
    ####节点####
    graph.add_node("process", process)
    tool_node = ToolNode(tools=tools)
    graph.add_node("tools", tool_node)

    ####边####
    graph.add_edge(START, "process") ###start -> process

    graph.add_conditional_edges(
        "process",     #process -> common_tool_should_continue
        common_tool_should_continue,
        {
            "continue": "tools", ###common_tool_should_continue 判断进入 tools 节点
            "end": END, ###common_tool_should_continue 判断进入 END 节点
        },
    )    
    graph.add_edge("tools", "process") ###tools -> process
    return graph



