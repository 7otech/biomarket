import axios from 'axios'

const client = axios.create({ baseURL: '/api/v1' })
client.interceptors.request.use((cfg) => {
  const t = localStorage.getItem('biomarket_admin_token')
  if (t) cfg.headers.Authorization = `Bearer ${t}`
  return cfg
})
client.interceptors.response.use(
  (r) => r,
  (e) => {
    if (e?.response?.status === 401) {
      localStorage.removeItem('biomarket_admin_token')
      if (location.pathname !== '/login') location.href = '/login'
    }
    return Promise.reject(e)
  },
)

export async function adminLogin(username, password) {
  const { data } = await client.post('/admin/login', { username, password })
  return data
}
export async function listRows(table, { q = '', page = 1, size = 50 } = {}) {
  const { data } = await client.get(`/admin/${table}`, { params: { q, page, size } })
  return data
}
export async function setStatus(table, id, status) {
  const { data } = await client.patch(`/admin/${table}/${id}/status`, { status })
  return data
}
export async function updateRow(table, id, fields) {
  const { data } = await client.put(`/admin/${table}/${id}`, { data: fields })
  return data
}
export async function deleteRow(table, id) {
  await client.delete(`/admin/${table}/${id}`)
}
