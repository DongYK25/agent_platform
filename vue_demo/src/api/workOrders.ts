import { ApiError, request, toQuery } from './http'
import type { PageQuery, WorkOrder, WorkOrderCreate, WorkOrderUpdate } from './types'

export function listWorkOrders(params: PageQuery = {}) {
  return request<WorkOrder[]>(`/workOrders${toQuery({ ...params })}`)
}

/** 后端没有单独的详情接口，按 id 过滤列表取第一条。 */
export async function getWorkOrder(id: number) {
  const rows = await request<WorkOrder[]>(`/workOrders${toQuery({ id })}`)
  const row = Array.isArray(rows) ? rows[0] : undefined
  if (!row) throw new ApiError(404, '工单不存在')
  return row
}

export function createWorkOrder(body: WorkOrderCreate) {
  return request<WorkOrder>('/workOrders', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export function updateWorkOrder(body: WorkOrderUpdate) {
  return request<WorkOrder>('/workOrders', {
    method: 'PUT',
    body: JSON.stringify(body),
  })
}

export function deleteWorkOrder(id: number) {
  return request<string>(`/workOrders${toQuery({ id })}`, { method: 'DELETE' })
}
