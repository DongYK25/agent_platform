import { request, toQuery } from './http'
import type { PageQuery, User, UserCreate, UserUpdate } from './types'

export function listUsers(params: PageQuery & { id?: number } = {}) {
  return request<User[]>(`/users${toQuery({ ...params })}`)
}

/** 后端成功时 data 为提示文本。 */
export function createUser(body: UserCreate) {
  return request<string>('/users', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export function updateUser(body: UserUpdate) {
  return request<string>('/users', {
    method: 'PUT',
    body: JSON.stringify(body),
  })
}

export function deleteUser(id: number) {
  return request<string>(`/users${toQuery({ id })}`, { method: 'DELETE' })
}
