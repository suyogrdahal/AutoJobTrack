import api from './api'

export function startLogin(force = false){
  // Use the api instance baseURL (or default) so we redirect to the backend host:port
  const base = api.defaults.baseURL || ''
  const url = `${base.replace(/\/$/, '')}/api/auth/login${force ? '?force=1' : ''}`
  // redirect browser to backend login
  window.location.href = url
}

export async function logout(){
  await api.post('/api/auth/logout')
  return true
}

export async function refresh(){
  const res = await api.post('/api/auth/refresh')
  return res.data
}

export async function me(){
  const res = await api.get('/api/auth/me')
  return res.data
}
