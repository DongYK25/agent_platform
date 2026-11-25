<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { errorMessage } from '../api/http'
import { createRole, deleteRole, listRoles, updateRole } from '../api/roles'
import type { Role } from '../api/types'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import Modal from '../components/Modal.vue'
import PageHeader from '../components/PageHeader.vue'
import { formatTime } from '../utils/format'

const pageSize = 10
const page = ref(1)
const roles = ref<Role[]>([])
const loading = ref(false)
const error = ref('')
const editorOpen = ref(false)
const saving = ref(false)
const editingId = ref<number | null>(null)
const formError = ref('')
const pendingDelete = ref<Role | null>(null)
const deleting = ref(false)

const form = reactive({
  role_name: '',
  remark: '',
})

const hasNext = computed(() => roles.value.length === pageSize)
const editorTitle = computed(() => (editingId.value == null ? '新建角色' : '编辑角色'))

async function load() {
  loading.value = true
  error.value = ''
  try {
    const data = await listRoles({ page: page.value, page_size: pageSize })
    roles.value = Array.isArray(data) ? data : []
  } catch (err) {
    roles.value = []
    error.value = errorMessage(err)
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  form.role_name = ''
  form.remark = ''
  formError.value = ''
  editorOpen.value = true
}

function openEdit(role: Role) {
  editingId.value = role.id
  form.role_name = role.role_name
  form.remark = role.remark ?? ''
  formError.value = ''
  editorOpen.value = true
}

async function save() {
  formError.value = ''
  const roleName = form.role_name.trim()
  if (!roleName) {
    formError.value = '请填写角色名'
    return
  }
  if (roleName.length > 32) {
    formError.value = '角色名最多 32 个字符'
    return
  }
  const body = { role_name: roleName, remark: form.remark.trim() || null }

  saving.value = true
  try {
    if (editingId.value == null) {
      await createRole(body)
    } else {
      await updateRole({ id: editingId.value, ...body })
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
    await deleteRole(pendingDelete.value.id)
    pendingDelete.value = null
    if (roles.value.length === 1 && page.value > 1) page.value -= 1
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

onMounted(load)
</script>

<template>
  <section class="page">
    <PageHeader title="角色" description="角色名需要与后端权限策略里的名称一致，例如 admin、manager。">
      <button class="btn btn--primary" type="button" @click="openCreate">新建角色</button>
    </PageHeader>

    <p v-if="error" class="banner">{{ error }}</p>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>角色名</th>
            <th>备注</th>
            <th>创建时间</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="5" class="muted">加载中…</td>
          </tr>
          <tr v-else-if="roles.length === 0">
            <td colspan="5" class="muted">还没有角色</td>
          </tr>
          <template v-else>
          <tr v-for="role in roles" :key="role.id">
            <td>{{ role.id }}</td>
            <td><strong>{{ role.role_name }}</strong></td>
            <td>{{ role.remark || '—' }}</td>
            <td>{{ formatTime(role.created_at) }}</td>
            <td class="row-actions">
              <button class="btn btn--ghost" type="button" @click="openEdit(role)">编辑</button>
              <button class="btn btn--ghost" type="button" @click="pendingDelete = role">删除</button>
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
      <form id="role-form" class="form" @submit.prevent="save">
        <label class="field">
          <span>角色名</span>
          <input v-model="form.role_name" maxlength="32" />
        </label>
        <label class="field">
          <span>备注</span>
          <textarea v-model="form.remark" rows="3" maxlength="255" />
        </label>
        <p v-if="formError" class="form-error">{{ formError }}</p>
      </form>
      <template #footer>
        <button class="btn btn--ghost" type="button" @click="editorOpen = false">取消</button>
        <button class="btn btn--primary" type="submit" form="role-form" :disabled="saving">
          {{ saving ? '保存中…' : '保存' }}
        </button>
      </template>
    </Modal>

    <ConfirmDialog
      :open="pendingDelete != null"
      title="删除角色"
      :message="pendingDelete ? `确定删除角色「${pendingDelete.role_name}」？使用该角色的用户将无法访问接口。` : ''"
      :pending="deleting"
      @cancel="pendingDelete = null"
      @confirm="confirmDelete"
    />
  </section>
</template>
