import { request, toQuery } from './http'
import type { PageQuery, Role, RoleCreate, RoleUpdate } from './types'

export function listRoles(params: PageQuery = {}) {
  return request<Role[]>(`/roles${toQuery({ ...params })}`)
}

export function createRole(body: RoleCreate) {
  return request<Role>('/roles', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export function updateRole(body: RoleUpdate) {
  return request<Role>('/roles', {
    method: 'PUT',
    body: JSON.stringify(body),
  })
}

export function deleteRole(id: number) {
  return request<string>(`/roles${toQuery({ id })}`, { method: 'DELETE' })
}
