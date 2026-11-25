/** 与后端 ResponseCommon 对应。业务数据在 data 里。 */
export interface ResponseCommon<T> {
  code: number
  msg: string
  data: T
}

/** 列表接口的通用分页参数，page 与 page_size 必须同时传。 */
export interface PageQuery {
  page?: number
  page_size?: number
}

export interface User {
  id: number
  user_uuid?: string
  username: string
  email?: string | null
  full_name?: string | null
  phone?: string | null
  role_id: number
  status?: string
  remark?: string | null
  created_at?: string
  updated_at?: string
}

export interface UserCreate {
  username: string
  password: string
  role_id: number
  email?: string | null
  full_name?: string | null
  phone?: string | null
  remark?: string | null
}

/** 后端 PUT 是整体覆盖，密码同样必填。 */
export interface UserUpdate extends UserCreate {
  id: number
}

export interface WorkOrder {
  id: number
  order_uuid?: string
  title: string
  content?: string | null
  status?: string
  order_type?: string | null
  priority?: string | null
  creator_id: number
  handler_id?: number | null
  remark?: string | null
  created_at?: string
  updated_at?: string
  finished_at?: string | null
}

export interface WorkOrderCreate {
  title: string
  creator_id: number
  content?: string | null
  status?: string
  order_type?: string | null
  priority?: string | null
  handler_id?: number | null
  remark?: string | null
  finished_at?: string | null
}

export interface WorkOrderUpdate extends WorkOrderCreate {
  id: number
}

export interface Role {
  id: number
  role_name: string
  remark?: string | null
  created_at?: string
  updated_at?: string
}

export interface RoleCreate {
  role_name: string
  remark?: string | null
}

export interface RoleUpdate extends RoleCreate {
  id: number
}

export interface KnowledgeBase {
  id: number
  user_id: number
  name: string
  description?: string | null
  embedding_model?: string
  vector_dimension?: number
  created_at?: string
  updated_at?: string
}

export interface KnowledgeBaseCreate {
  name: string
  description?: string | null
}

export interface KnowledgeBaseUpdate extends KnowledgeBaseCreate {
  id: number
}

/** 文档状态：pending / processing / completed / failed */
export interface KnowledgeDocument {
  id: number
  kb_id: number
  filename: string
  file_type: string
  file_path: string
  file_hash: string
  status: string
  error_message?: string | null
  created_at?: string
  updated_at?: string
}
