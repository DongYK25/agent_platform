<script setup lang="ts">
import { sendKnowledgeAgentMessage } from '../api/agent'
import AgentChat from '../components/AgentChat.vue'

const suggestions = [
  '公司的年假和调休制度是什么？',
  '新员工入职需要完成哪些事项？',
  '如何申请办公设备或软件权限？',
  '差旅费用的报销标准是什么？',
]
</script>

<template>
  <AgentChat
    mark="知"
    title="企业知识库助手"
    subtitle="查询公司制度、业务流程和内部办事指南"
    welcome-text="你可以向我咨询公司制度、工作流程、系统使用等内部知识。"
    :suggestions="suggestions"
    typing-text="正在查询知识库…"
    placeholder="请输入你想了解的公司问题…"
    footnote="内容由企业知识库生成，请结合最新制度文件核实重要信息。"
    empty-reply="暂时没有查询到相关内容。"
    :send="sendKnowledgeAgentMessage"
  />
</template>
