import { reactive } from 'vue'

const TOKEN_KEY = 'agent_platform_token'
const NAME_KEY = 'agent_platform_username'

export const session = reactive({
  token: localStorage.getItem(TOKEN_KEY) ?? '',
  username: localStorage.getItem(NAME_KEY) ?? '',
})

export function setSession(token: string, username: string) {
  session.token = token
  session.username = username
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(NAME_KEY, username)
}

interface TokenPayload {
  id?: number
  uid?: string
  username?: string
  role_id?: number
  exp?: number
}

/** 只解码 JWT 的 payload 取展示/提交用的字段，不做签名校验（校验由后端负责）。 */
export function tokenPayload(): TokenPayload | null {
  const part = session.token.split('.')[1]
  if (!part) return null
  try {
    const base64 = part.replace(/-/g, '+').replace(/_/g, '/')
    const padded = base64.padEnd(base64.length + ((4 - (base64.length % 4)) % 4), '=')
    const bytes = Uint8Array.from(atob(padded), (char) => char.charCodeAt(0))
    return JSON.parse(new TextDecoder().decode(bytes)) as TokenPayload
  } catch {
    return null
  }
}

export function currentUserId() {
  const id = tokenPayload()?.id
  return typeof id === 'number' ? id : null
}

export function clearSession() {
  session.token = ''
  session.username = ''
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(NAME_KEY)
}
