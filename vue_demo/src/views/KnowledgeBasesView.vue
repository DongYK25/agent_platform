<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { errorMessage } from '../api/http'
import {
  createKnowledgeBase,
  deleteKnowledgeBase,
  listKnowledgeBases,
  updateKnowledgeBase,
} from '../api/knowledgeBases'
import type { KnowledgeBase } from '../api/types'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import Modal from '../components/Modal.vue'
import PageHeader from '../components/PageHeader.vue'
import { formatTime } from '../utils/format'

const pageSize = 10
const page = ref(1)
const bases = ref<KnowledgeBase[]>([])
const loading = ref(false)
const error = ref('')
const editorOpen = ref(false)
const saving = ref(false)
const editingId = ref<number | null>(null)
const formError = ref('')
const pendingDelete = ref<KnowledgeBase | null>(null)
const deleting = ref(false)

const form = reactive({
  name: '',
  description: '',
})

const hasNext = computed(() => bases.value.length === pageSize)
const editorTitle = computed(() => (editingId.value == null ? '新建知识库' : '编辑知识库'))

async function load() {
  loading.value = true
  error.value = ''
  try {
    const data = await listKnowledgeBases({ page: page.value, page_size: pageSize })
    bases.value = Array.isArray(data) ? data : []
  } catch (err) {
    bases.value = []
    error.value = errorMessage(err)
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  form.name = ''
  form.description = ''
  formError.value = ''
  editorOpen.value = true
}

function openEdit(base: KnowledgeBase) {
  editingId.value = base.id
  form.name = base.name
  form.description = base.description ?? ''
  formError.value = ''
  editorOpen.value = true
}

async function save() {
  formError.value = ''
  const name = form.name.trim()
  if (!name) {
    formError.value = '请填写知识库名称'
    return
  }
  if (name.length > 100) {
    formError.value = '名称最多 100 个字符'
    return
  }
  const body = { name, description: form.description.trim() || null }

  saving.value = true
  try {
    if (editingId.value == null) {
      await createKnowledgeBase(body)
    } else {
      await updateKnowledgeBase({ id: editingId.value, ...body })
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
    await deleteKnowledgeBase(pendingDelete.value.id)
    pendingDelete.value = null
    if (bases.value.length === 1 && page.value > 1) page.value -= 1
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
    <PageHeader title="知识库" description="点击知识库名称查看其中的文档，并上传或删除文档。">
      <button class="btn btn--primary" type="button" @click="openCreate">新建知识库</button>
    </PageHeader>

    <p v-if="error" class="banner">{{ error }}</p>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>名称</th>
            <th>描述</th>
            <th>向量模型</th>
            <th>创建时间</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="5" class="muted">加载中…</td>
          </tr>
          <tr v-else-if="bases.length === 0">
            <td colspan="5" class="muted">还没有知识库</td>
          </tr>
          <template v-else>
          <tr v-for="base in bases" :key="base.id">
            <td>
              <RouterLink class="link" :to="`/knowledge-bases/${base.id}`">
                <strong>{{ base.name }}</strong>
              </RouterLink>
              <small>ID {{ base.id }}</small>
            </td>
            <td class="cell-clip">{{ base.description || '—' }}</td>
            <td>
              <span class="cell-clip" :title="base.embedding_model">{{ base.embedding_model || '—' }}</span>
              <small v-if="base.vector_dimension">{{ base.vector_dimension }} 维</small>
            </td>
            <td>{{ formatTime(base.created_at) }}</td>
            <td class="row-actions">
              <RouterLink class="btn btn--ghost" :to="`/knowledge-bases/${base.id}`">文档</RouterLink>
              <button class="btn btn--ghost" type="button" @click="openEdit(base)">编辑</button>
              <button class="btn btn--ghost" type="button" @click="pendingDelete = base">删除</button>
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
      <form id="kb-form" class="form" @submit.prevent="save">
        <label class="field">
          <span>名称</span>
          <input v-model="form.name" maxlength="100" />
        </label>
        <label class="field">
          <span>描述</span>
          <textarea v-model="form.description" rows="3" placeholder="可选" />
        </label>
        <p v-if="formError" class="form-error">{{ formError }}</p>
      </form>
      <template #footer>
        <button class="btn btn--ghost" type="button" @click="editorOpen = false">取消</button>
        <button class="btn btn--primary" type="submit" form="kb-form" :disabled="saving">
          {{ saving ? '保存中…' : '保存' }}
        </button>
      </template>
    </Modal>

    <ConfirmDialog
      :open="pendingDelete != null"
      title="删除知识库"
      :message="pendingDelete ? `确定删除知识库「${pendingDelete.name}」？` : ''"
      :pending="deleting"
      @cancel="pendingDelete = null"
      @confirm="confirmDelete"
    />
  </section>
</template>
