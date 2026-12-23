import { createRouter, createWebHistory } from 'vue-router'
import AppShell from '../layouts/AppShell.vue'
import { session } from '../session'
import ChatView from '../views/ChatView.vue'
import KnowledgeAgentView from '../views/KnowledgeAgentView.vue'
import KnowledgeBasesView from '../views/KnowledgeBasesView.vue'
import KnowledgeDocumentsView from '../views/KnowledgeDocumentsView.vue'
import LoginView from '../views/LoginView.vue'
import RolesView from '../views/RolesView.vue'
import WorkOrderAgentView from '../views/WorkOrderAgentView.vue'
import UsersView from '../views/UsersView.vue'
import WorkOrdersView from '../views/WorkOrdersView.vue'

declare module 'vue-router' {
  interface RouteMeta {
    public?: boolean
    title?: string
    fill?: boolean
  }
}

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      component: LoginView,
      meta: { public: true, title: '登录' },
    },
    {
      path: '/',
      component: AppShell,
      children: [
        { path: '', redirect: '/work-orders' },
        { path: 'users', component: UsersView, meta: { title: '用户' } },
        { path: 'work-orders', component: WorkOrdersView, meta: { title: '工单' } },
        { path: 'roles', component: RolesView, meta: { title: '角色' } },
        { path: 'knowledge-bases', component: KnowledgeBasesView, meta: { title: '知识库' } },
        {
          path: 'knowledge-bases/:id',
          component: KnowledgeDocumentsView,
          meta: { title: '知识库文档' },
        },
        { path: 'chat', component: ChatView, meta: { title: '对话', fill: true } },
        {
          path: 'knowledge-agent',
          component: KnowledgeAgentView,
          meta: { title: '企业知识助手', fill: true },
        },
        {
          path: 'work-order-agent',
          component: WorkOrderAgentView,
          meta: { title: '工单助手', fill: true },
        },
      ],
    },
  ],
})

router.beforeEach((to) => {
  if (to.path === '/login' && session.token) return '/work-orders'
  if (to.meta.public || session.token) return true
  return { path: '/login', query: { redirect: to.fullPath } }
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · 工单台` : '工单台'
})
