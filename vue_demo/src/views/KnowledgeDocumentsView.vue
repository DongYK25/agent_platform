<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { errorMessage } from '../api/http'
import {
  deleteDocument,
  getKnowledgeBase,
  listDocuments,
  uploadDocument,
} from '../api/knowledgeBases'
import type { KnowledgeBase, KnowledgeDocument } from '../api/types'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import PageHeader from '../components/PageHeader.vue'
import { formatTime } from '../utils/format'

/** 与后端 ImportRAG 支持的类型保持一致。 */
const ACCEPT = '.txt,.md'
const ALLOWED_EXT = ['txt', 'md']

const statusLabels: Record<string, string> = {
  pending: '待处理',
  processing: '处理中',
  completed: '已完成',
  failed: '失败',
}

const route = useRoute()
const pageSize = 10
const page = ref(1)
const base = ref<KnowledgeBase | null>(null)
const documents = ref<KnowledgeDocument[]>([])
const loading = ref(false)
const error = ref('')
const notice = ref('')
const uploading = ref(false)
const fileInput = ref<HTMLInputElement | null>(null)
const pendingDelete = ref<KnowledgeDocument | null>(null)
const deleting = ref(false)

const kbId = computed(() => Number(route.params.id))
const hasNext = computed(() => documents.value.length === pageSize)
const title = computed(() => base.value?.name ?? `知识库 #${kbId.value}`)

function statusClass(status: string) {
  return `badge badge--${status}`
}

async function loadBase() {
  try {
    base.value = await getKnowledgeBase(kbId.value)
    if (!base.value) error.value = '知识库不存在或已删除'
  } catch (err) {
    error.value = errorMessage(err)
  }
}

async function load() {
  loading.value = true
  try {
    const data = await listDocuments(kbId.value, { page: page.value, page_size: pageSize })
    documents.value = Array.isArray(data) ? data : []
  } catch (err) {
    documents.value = []
    error.value = errorMessage(err)
  } finally {
    loading.value = false
  }
}

function chooseFile() {
  fileInput.value?.click()
}

async function onFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  // 清空，允许重复选择同一个文件。
  input.value = ''
  if (!file) return

  error.value = ''
  notice.value = ''
  const ext = file.name.split('.').pop()?.toLowerCase() ?? ''
  if (!ALLOWED_EXT.includes(ext)) {
    error.value = `只支持 ${ACCEPT} 文件`
    return
  }

  uploading.value = true
  try {
    const doc = await uploadDocument(kbId.value, file)
    notice.value = `「${doc?.filename ?? file.name}」上传完成`
    page.value = 1
    await load()
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    uploading.value = false
  }
}

async function confirmDelete() {
  if (!pendingDelete.value) return
  deleting.value = true
  error.value = ''
  notice.value = ''
  try {
    await deleteDocument(pendingDelete.value.id)
    pendingDelete.value = null
    if (documents.value.length === 1 && page.value > 1) page.value -= 1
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

watch(
  kbId,
  (id) => {
    base.value = null
    documents.value = []
    error.value = ''
    notice.value = ''
    page.value = 1
    if (!Number.isInteger(id) || id < 1) {
      error.value = '知识库 ID 无效'
      return
    }
    loadBase()
    load()
  },
  { immediate: true },
)
</script>

<template>
  <section class="page">
    <RouterLink class="back-link" to="/knowledge-bases">← 返回知识库列表</RouterLink>

    <PageHeader :title="title" :description="base?.description || `上传 ${ACCEPT} 文档，后端会切分并向量化入库。`">
      <input ref="fileInput" type="file" :accept="ACCEPT" hidden @change="onFileChange" />
      <button class="btn btn--primary" type="button" :disabled="uploading || !base" @click="chooseFile">
        {{ uploading ? '上传并处理中…' : '上传文档' }}
      </button>
    </PageHeader>

    <p v-if="error" class="banner">{{ error }}</p>
    <p v-if="notice" class="banner banner--ok">{{ notice }}</p>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>文件名</th>
            <th>类型</th>
            <th>状态</th>
            <th>上传时间</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="5" class="muted">加载中…</td>
          </tr>
          <tr v-else-if="documents.length === 0">
            <td colspan="5" class="muted">还没有文档</td>
          </tr>
          <template v-else>
          <tr v-for="doc in documents" :key="doc.id">
            <td>
              <strong>{{ doc.filename }}</strong>
              <small :title="doc.file_hash">{{ doc.file_hash.slice(0, 12) }}</small>
            </td>
            <td>{{ doc.file_type || '—' }}</td>
            <td>
              <span :class="statusClass(doc.status)">{{ statusLabels[doc.status] ?? doc.status }}</span>
              <small v-if="doc.error_message" class="text-danger">{{ doc.error_message }}</small>
            </td>
            <td>{{ formatTime(doc.created_at) }}</td>
            <td class="row-actions">
              <button class="btn btn--ghost" type="button" @click="pendingDelete = doc">删除</button>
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

    <ConfirmDialog
      :open="pendingDelete != null"
      title="删除文档"
      :message="pendingDelete ? `确定删除文档「${pendingDelete.filename}」？` : ''"
      :pending="deleting"
      @cancel="pendingDelete = null"
      @confirm="confirmDelete"
    />
  </section>
</template>
