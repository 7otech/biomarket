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

/* ─── 后台补全：仪表盘/管理员/角色/日志/邮件/密码重置 ─── */
export async function getDashboard() {
  const { data } = await client.get('/admin/dashboard')
  return data
}
export async function getMe() {
  const { data } = await client.get('/admin/me')
  return data
}
export async function changeMyPassword(old_password, new_password) {
  const { data } = await client.post('/admin/me/password', { old_password, new_password })
  return data
}
export async function listAdmins() {
  const { data } = await client.get('/admin/admins')
  return data
}
export async function createAdmin(input) {
  const { data } = await client.post('/admin/admins', input)
  return data
}
export async function updateAdmin(id, input) {
  const { data } = await client.put(`/admin/admins/${id}`, input)
  return data
}
export async function resetAdminPassword(id) {
  const { data } = await client.post(`/admin/admins/${id}/password`)
  return data
}
export async function getPermCatalog() {
  const { data } = await client.get('/admin/roles/catalog')
  return data
}
export async function listRoles() {
  const { data } = await client.get('/admin/roles')
  return data
}
export async function createRole(input) {
  const { data } = await client.post('/admin/roles', input)
  return data
}
export async function updateRole(id, input) {
  const { data } = await client.put(`/admin/roles/${id}`, input)
  return data
}
export async function deleteRole(id) {
  await client.delete(`/admin/roles/${id}`)
}
export async function resetDeveloperPassword(id) {
  const { data } = await client.post(`/admin/developers/${id}/password`)
  return data
}
export async function listAdminLogs(params) {
  const { data } = await client.get('/admin/logs/admin', { params })
  return data
}
export async function listLoginLogs(params) {
  const { data } = await client.get('/admin/logs/login', { params })
  return data
}
export async function getMailConfig() {
  const { data } = await client.get('/admin/mail/config')
  return data
}
export async function sendMailTest(to) {
  const { data } = await client.post('/admin/mail/test', { to })
  return data
}
