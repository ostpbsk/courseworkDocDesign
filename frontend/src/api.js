import { reactive } from 'vue'

const TOKEN_KEY = 'stockroom_token'
export const session = reactive({ token: sessionStorage.getItem(TOKEN_KEY) || '', user: null })

export function clearSession() {
  session.token = ''
  session.user = null
  sessionStorage.removeItem(TOKEN_KEY)
}

export function setSession(data) {
  session.token = data.token
  session.user = data.user
  sessionStorage.setItem(TOKEN_KEY, data.token)
}

export async function api(path, options = {}) {
  const headers = { Accept: 'application/json', ...options.headers }
  if (session.token) headers.Authorization = `Bearer ${session.token}`
  if (options.body !== undefined) headers['Content-Type'] = 'application/json'
  let response
  try {
    response = await fetch(`/api${path}`, { ...options, headers, body: options.body === undefined ? undefined : JSON.stringify(options.body) })
  } catch {
    throw new Error('Немає зв’язку із сервером. Перевірте, чи запущено Flask.')
  }
  let data
  try { data = await response.json() } catch { throw new Error('Сервер повернув некоректну відповідь.') }
  if (!response.ok) {
    if (response.status === 401 && path !== '/auth/login') {
      clearSession()
      window.location.hash = '#/login'
    }
    throw new Error(data.error || `Помилка ${response.status}`)
  }
  return data
}

export async function restoreSession() {
  if (!session.token) return false
  if (session.user) return true
  try { session.user = await api('/auth/me'); return true }
  catch { clearSession(); return false }
}
