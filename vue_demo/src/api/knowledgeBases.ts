import { request, toQuery } from './http'
import type {
  KnowledgeBase,
  KnowledgeBaseCreate,
  KnowledgeBaseUpdate,
  KnowledgeDocument,
  PageQuery,
} from './types'

export function listKnowledgeBases(params: PageQuery & { id?: number } = {}) {
  return request<KnowledgeBase[]>(`/knowledgeBases${toQuery({ ...params })}`)
}

/** 后端没有单独的详情接口，按 id 过滤列表取第一条。 */
export async function getKnowledgeBase(id: number) {
  const rows = await listKnowledgeBases({ id })
  return (Array.isArray(rows) ? rows[0] : undefined) ?? null
}

export function createKnowledgeBase(body: KnowledgeBaseCreate) {
  return request<KnowledgeBase>('/knowledgeBases', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export function updateKnowledgeBase(body: KnowledgeBaseUpdate) {
  return request<KnowledgeBase>('/knowledgeBases', {
    method: 'PUT',
    body: JSON.stringify(body),
  })
}

export function deleteKnowledgeBase(id: number) {
  return request<string>(`/knowledgeBases${toQuery({ id })}`, { method: 'DELETE' })
}

export function listDocuments(kbId: number, params: PageQuery = {}) {
  return request<KnowledgeDocument[]>(`/knowledgeDocuments${toQuery({ kb_id: kbId, ...params })}`)
}

/** multipart 上传：kb_id + file。后端会同步完成切分和向量化，耗时较长。 */
export function uploadDocument(kbId: number, file: File) {
  const body = new FormData()
  body.append('kb_id', String(kbId))
  body.append('file', file)
  return request<KnowledgeDocument>('/knowledgeDocuments', { method: 'POST', body })
}

export function deleteDocument(id: number) {
  return request<string>(`/knowledgeDocuments${toQuery({ id })}`, { method: 'DELETE' })
}
