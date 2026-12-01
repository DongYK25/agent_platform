
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from agent.baseConfig import get_connection_info
from agent.baseCheckpointer import thread_config
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage, RemoveMessage
from langgraph.graph import StateGraph

# 注意：Windows 下 psycopg 异步模式不支持默认的 ProactorEventLoop，
# 运行时需要使用 SelectorEventLoop（见 workOrderQuery.py 的 __main__）。

class AsyncShortMemoryCheckpointer:
    """ShortMemoryCheckpointer 的异步版本。调用前假定 checkpoint 表已经存在。"""

    _conninfo = get_connection_info()

    def __init__(self, graph: StateGraph) -> None:
        self.graph = graph

    async def chat(
        self,
        user_input: str,
        session_uid: str,
        user_uid: str,
        user_id: int | None = None,
    ) -> str:
        """只提交本轮输入；历史读取、状态合并和持久化均由 AsyncPostgresSaver 完成。

        user_id 由调用方从登录信息中取得后传入，写进 state，供工具做数据权限过滤。
        """
        config = thread_config(user_uid=user_uid, session_uid=session_uid)

        # from_conn_string 是异步上下文管理器，checkpointer 绑定这条连接，所以必须在 with 内 compile。
        async with AsyncPostgresSaver.from_conn_string(self._conninfo) as checkpointer:
            agent = self.graph.compile(checkpointer=checkpointer)
            result = await agent.ainvoke(
                {"messages": [HumanMessage(content=user_input)], "user_id": user_id},
                config=config,
            )

        reply = result["messages"][-1].content
        return reply if isinstance(reply, str) else str(reply)

    async def removeMessage(
        self,
        session_uid: str,
        user_uid: str,
        keep_last: int = 3,
    ) -> int:
        """从当前会话状态中移除较早的消息，只保留最后 keep_last 条。"""
        if keep_last < 0:
            raise ValueError("keep_last 不能小于 0")

        config = thread_config(user_uid=user_uid, session_uid=session_uid)

        async with AsyncPostgresSaver.from_conn_string(self._conninfo) as checkpointer:
            agent = self.graph.compile(checkpointer=checkpointer)
            state = await agent.aget_state(config)
            messages = list(state.values.get("messages", []))

            old_messages = messages[:-keep_last] if keep_last else messages
            removals = [
                RemoveMessage(id=message.id)
                for message in old_messages
                if message.id is not None
            ]

            if removals:
                # messages 字段必须使用 add_messages reducer，RemoveMessage 才能生效。
                await agent.aupdate_state(config, {"messages": removals})

        return len(removals)

    @classmethod
    async def read(cls, user_uid: str, session_uid: str) -> list[BaseMessage]:
        """读取该用户在该会话中已保存的消息。没有记录时返回空列表。"""
        config = thread_config(user_uid=user_uid, session_uid=session_uid)

        async with AsyncPostgresSaver.from_conn_string(cls._conninfo) as checkpointer:
            state = await checkpointer.aget(config)

        if not state:
            return []
        messages = state["channel_values"].get("messages", [])
        for message in messages:
            print(message.type, message.content)
        return list(messages)

    @classmethod
    def filter_display_messages(cls, messages: list[BaseMessage]) -> list[BaseMessage]:
        """过滤出适合前端展示的对话消息。纯内存操作，不需要异步。"""
        result = []

        for message in messages:
            if isinstance(message, HumanMessage):
                result.append(message)

            elif isinstance(message, AIMessage):
                # 排除工具调用消息
                if not message.tool_calls:
                    result.append(message)

        return result

    @classmethod
    async def setup(cls) -> None:
        """执行官方迁移并创建 checkpoint 表。"""
        async with AsyncPostgresSaver.from_conn_string(cls._conninfo) as checkpointer:
            await checkpointer.setup()
