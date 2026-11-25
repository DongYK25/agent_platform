<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { errorMessage } from '../api/http'
import { listRoles } from '../api/roles'
import type { Role, User, UserCreate } from '../api/types'
import { createUser, deleteUser, listUsers, updateUser } from '../api/users'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import Modal from '../components/Modal.vue'
import PageHeader from '../components/PageHeader.vue'
import { formatTime, userStatusLabel } from '../utils/format'

const pageSize = 10
const page = ref(1)
const users = ref<User[]>([])
const roles = ref<Role[]>([])
const loading = ref(false)
const error = ref('')
const editorOpen = ref(false)
const saving = ref(false)
const editingId = ref<number | null>(null)
const formError = ref('')
const pendingDelete = ref<User | null>(null)
const deleting = ref(false)

const form = reactive({
  username: '',
  password: '',
  role_id: '',
  email: '',
  full_name: '',
  phone: '',
  remark: '',
})

const hasNext = computed(() => users.value.length === pageSize)
const editorTitle = computed(() => (editingId.value == null ? '新建用户' : '编辑用户'))
const roleNames = computed(() => new Map(roles.value.map((role) => [role.id, role.role_name])))

function roleLabel(roleId: number) {
  return roleNames.value.get(roleId) ?? `#${roleId}`
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    const data = await listUsers({ page: page.value, page_size: pageSize })
    users.value = Array.isArray(data) ? data : []
  } catch (err) {
    users.value = []
    error.value = errorMessage(err)
  } finally {
    loading.value = false
  }
}

async function loadRoles() {
  try {
    const data = await listRoles({ page: 1, page_size: 100 })
    roles.value = Array.isArray(data) ? data : []
  } catch (err) {
    error.value = errorMessage(err)
  }
}

function resetForm() {
  form.username = ''
  form.password = ''
  form.role_id = roles.value[0] ? String(roles.value[0].id) : ''
  form.email = ''
  form.full_name = ''
  form.phone = ''
  form.remark = ''
  formError.value = ''
}

function openCreate() {
  editingId.value = null
  resetForm()
  editorOpen.value = true
}

function openEdit(user: User) {
  editingId.value = user.id
  resetForm()
  form.username = user.username
  form.role_id = String(user.role_id)
  form.email = user.email ?? ''
  form.full_name = user.full_name ?? ''
  form.phone = user.phone ?? ''
  form.remark = user.remark ?? ''
  editorOpen.value = true
}

async function save() {
  formError.value = ''
  const username = form.username.trim()
  if (username.length < 3) {
    formError.value = '用户名至少 3 位'
    return
  }
  if (form.password.length < 6) {
    formError.value = '密码至少 6 位'
    return
  }
  const roleId = Number(form.role_id)
  if (!form.role_id || !Number.isInteger(roleId)) {
    formError.value = '请选择角色'
    return
  }

  const body: UserCreate = {
    username,
    password: form.password,
    role_id: roleId,
    email: form.email.trim() || null,
    full_name: form.full_name.trim() || null,
    phone: form.phone.trim() || null,
    remark: form.remark.trim() || null,
  }

  saving.value = true
  try {
    if (editingId.value == null) {
      await createUser(body)
    } else {
      await updateUser({ id: editingId.value, ...body })
    }
    editorOpen.value = false
    await load()
  } catch (err) {
    formError.value = errorMessage(err)
  } finally {
    saving.value = false
  }
}

async function confirmDelete() {
  if (!pendingDelete.value) return
  deleting.value = true
  try {
    await deleteUser(pendingDelete.value.id)
    pendingDelete.value = null
    if (users.value.length === 1 && page.value > 1) page.value -= 1
    await load()
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    deleting.value = false
  }
}

function prevPage() {
  if (page.value === 1) return
  page.value -= 1
  load()
}

function nextPage() {
  if (!hasNext.value) return
  page.value += 1
  load()
}

onMounted(() => {
  loadRoles()
  load()
})
</script>

<template>
  <section class="page">
    <PageHeader title="用户" description="查看、新建和修改账号。保存时需要重新填写密码。">
      <button class="btn btn--primary" type="button" @click="openCreate">新建用户</button>
    </PageHeader>

    <p v-if="error" class="banner">{{ error }}</p>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>用户名</th>
            <th>角色</th>
            <th>姓名</th>
            <th>邮箱</th>
            <th>电话</th>
            <th>状态</th>
            <th>创建时间</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="8" class="muted">加载中…</td>
          </tr>
          <tr v-else-if="users.length === 0">
            <td colspan="8" class="muted">还没有用户</td>
          </tr>
          <template v-else>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.username }}</td>
            <td><span class="badge">{{ roleLabel(user.role_id) }}</span></td>
            <td>{{ user.full_name || '—' }}</td>
            <td>{{ user.email || '—' }}</td>
            <td>{{ user.phone || '—' }}</td>
            <td><span class="badge">{{ userStatusLabel(user.status) }}</span></td>
            <td>{{ formatTime(user.created_at) }}</td>
            <td class="row-actions">
              <button class="btn btn--ghost" type="button" @click="openEdit(user)">编辑</button>
              <button class="btn btn--ghost" type="button" @click="pendingDelete = user">删除</button>
            </td>
          </tr>
          </template>
        </tbody>
      </table>
    </div>

    <footer class="pager">
      <button class="btn btn--ghost" type="button" :disabled="page === 1 || loading" @click="prevPage">
        上一页
      </button>
      <span>第 {{ page }} 页</span>
      <button class="btn btn--ghost" type="button" :disabled="!hasNext || loading" @click="nextPage">
        下一页
      </button>
    </footer>

    <Modal v-model="editorOpen" :title="editorTitle">
      <form id="user-form" class="form form--grid" @submit.prevent="save">
        <label class="field">
          <span>用户名</span>
          <input v-model="form.username" autocomplete="off" />
        </label>
        <label class="field">
          <span>角色</span>
          <select v-model="form.role_id">
            <option value="" disabled>请选择</option>
            <option v-for="role in roles" :key="role.id" :value="String(role.id)">
              {{ role.role_name }}
            </option>
          </select>
        </label>
        <label class="field field--wide">
          <span>密码</span>
          <input
            v-model="form.password"
            type="password"
            autocomplete="new-password"
            :placeholder="editingId == null ? '至少 6 位' : '后端整体覆盖，需要重新填写'"
          />
        </label>
        <label class="field">
          <span>姓名</span>
          <input v-model="form.full_name" placeholder="可选" />
        </label>
        <label class="field">
          <span>电话</span>
          <input v-model="form.phone" placeholder="可选" />
        </label>
        <label class="field field--wide">
          <span>邮箱</span>
          <input v-model="form.email" type="email" placeholder="可选" />
        </label>
        <label class="field field--wide">
          <span>备注</span>
          <textarea v-model="form.remark" rows="2" />
        </label>
        <p v-if="formError" class="form-error field--wide">{{ formError }}</p>
      </form>
      <template #footer>
        <button class="btn btn--ghost" type="button" @click="editorOpen = false">取消</button>
        <button class="btn btn--primary" type="submit" form="user-form" :disabled="saving">
          {{ saving ? '保存中…' : '保存' }}
        </button>
      </template>
    </Modal>

    <ConfirmDialog
      :open="pendingDelete != null"
      title="删除用户"
      :message="pendingDelete ? `确定删除 ${pendingDelete.username}？` : ''"
      :pending="deleting"
      @cancel="pendingDelete = null"
      @confirm="confirmDelete"
    />
  </section>
</template>
