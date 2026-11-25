<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { login } from '../api/auth'
import { errorMessage } from '../api/http'
import { setSession } from '../session'

const route = useRoute()
const router = useRouter()
const pending = ref(false)
const error = ref('')

const form = reactive({
  username: '',
  password: '',
})

function safeRedirect() {
  const value = route.query.redirect
  if (typeof value === 'string' && value.startsWith('/') && !value.startsWith('//')) return value
  return '/work-orders'
}

async function submit() {
  error.value = ''
  const username = form.username.trim()
  if (!username) {
    error.value = '请填写用户名'
    return
  }
  if (!form.password) {
    error.value = '请填写密码'
    return
  }

  pending.value = true
  try {
    const token = await login(username, form.password)
    if (!token) {
      error.value = '登录没有返回 token'
      return
    }
    setSession(token, username)
    await router.push(safeRedirect())
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <div class="login">
    <section class="login__intro">
      <p class="eyebrow">Agent Platform</p>
      <h1>把用户、工单、知识库和对话放在同一张工作台。</h1>
      <ul>
        <li>管理账号与角色</li>
        <li>创建并跟进工单</li>
        <li>维护知识库文档</li>
      </ul>
    </section>

    <section class="login__panel">
      <h2>登录</h2>
      <p class="muted-text">账号由管理员在「用户」页面创建。</p>

      <form class="form" @submit.prevent="submit">
        <label class="field">
          <span>用户名</span>
          <input v-model="form.username" autocomplete="username" />
        </label>
        <label class="field">
          <span>密码</span>
          <input v-model="form.password" type="password" autocomplete="current-password" />
        </label>
        <p v-if="error" class="form-error">{{ error }}</p>
        <button class="btn btn--primary" type="submit" :disabled="pending">
          {{ pending ? '提交中…' : '进入工作台' }}
        </button>
      </form>
    </section>
  </div>
</template>
