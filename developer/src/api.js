import axios from 'axios'

const client = axios.create({ baseURL: '/api/v1' })
client.interceptors.request.use((cfg) => {
  const t = localStorage.getItem('biomarket_dev_token')
  if (t) cfg.headers.Authorization = `Bearer ${t}`
  return cfg
})
client.interceptors.response.use(
  (r) => r,
  (e) => {
    if (e?.response?.status === 401) {
      localStorage.removeItem('biomarket_dev_token')
      if (location.pathname !== '/auth') location.href = '/auth'
    }
    return Promise.reject(e)
  },
)

export async function register(input) {
  const { data } = await client.post('/developers/register', input)
  return data
}
export async function login(input) {
  const { data } = await client.post('/developers/login', input)
  return data
}
export async function getMe() {
  const { data } = await client.get('/developers/me')
  return data
}
export async function updateMe(input) {
  const { data } = await client.put('/developers/me', input)
  return data
}
export async function myItems() {
  const { data } = await client.get('/dev/items')
  return data
}
export async function createItem(kind, input) {
  const { data } = await client.post(`/dev/${kind}`, input)
  return data
}
export async function updateItem(kind, id, input) {
  const { data } = await client.put(`/dev/${kind}/${id}`, input)
  return data
}
export async function deleteItem(kind, id) {
  await client.delete(`/dev/${kind}/${id}`)
}
export async function uploadPackage(kind, id, file) {
  const fd = new FormData()
  fd.append('file', file)
  const { data } = await client.post(`/dev/${kind}/${id}/package`, fd)
  return data
}

export async function forgotPassword(email) {
  const { data } = await client.post('/developers/forgot-password', { email })
  return data
}
export async function resetPassword({ email, code, newPassword }) {
  const { data } = await client.post('/developers/reset-password', {
    email, code, new_password: newPassword,
  })
  return data
}
