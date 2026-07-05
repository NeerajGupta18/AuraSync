const BASE = '/api'

async function req(method, path, body = null, isForm = false) {
  const opts = { method, headers: isForm ? {} : { 'Content-Type': 'application/json' } }
  if (body) opts.body = isForm ? body : JSON.stringify(body)
  const res = await fetch(`${BASE}${path}`, opts)
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  return res.json()
}

export const getHealth        = ()          => req('GET', '/health')
export const listPersonas     = ()          => req('GET', '/personas')
export const getPersona       = (n)         => req('GET', `/personas/${encodeURIComponent(n)}`)
export const deletePersona    = (n)         => req('DELETE', `/personas/${encodeURIComponent(n)}`)
export const simulate         = (d, r, c)   => req('POST', '/simulate', { draft_message: d, recipient_name: r, context_note: c || undefined })
export const getHistory       = (n, l = 10) => req('GET', `/simulate/history/${encodeURIComponent(n)}?limit=${l}`)

export const uploadChat = (file, alias = 'You', name = '') => {
  const form = new FormData()
  form.append('file', file)
  form.append('user_alias', alias)
  form.append('recipient_name', name)
  return req('POST', '/personas/upload', form, true)
}
