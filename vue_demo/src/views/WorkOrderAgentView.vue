<script setup lang="ts">
import { sendWorkOrderAgentMessage } from '../api/agent'
import AgentChat from '../components/AgentChat.vue'

const suggestions = [
  '帮我查一下我待处理的工单',
  '我最近创建了哪些工单？',
  '有哪些高优先级的工单？',
  '处理中的工单有几个？',
]
</script>

<template>
  <AgentChat
    mark="工"
    title="工单助手"
    subtitle="用对话的方式查询你的工单"
    welcome-text="你可以问我工单的状态、优先级和处理进度，我只会查询你本人的工单。"
    :suggestions="suggestions"
    typing-text="正在查询工单…"
    placeholder="例如：帮我查一下我待处理的工单"
    footnote="回复由 AI 根据工单数据生成，以工单页面为准。"
    empty-reply="暂时没有查询到相关工单。"
    :send="sendWorkOrderAgentMessage"
  />
</template>
