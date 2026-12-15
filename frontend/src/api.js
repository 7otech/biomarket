import axios from 'axios'

const client = axios.create({ baseURL: '/api/v1' })

export const KIND_LABELS = { experts: '专家', skills: '技能', connectors: '连接器' }

export async function listCatalog(kind, { q = '', domain = '', tag = '', page = 1, size = 24 } = {}) {
  const { data } = await client.get(`/catalog/${kind}`, { params: { q, domain, tag, page, size } })
  return data
}

export async function getItem(kind, slug) {
  const { data } = await client.get(`/catalog/${kind}/${slug}`)
  return data
}

export async function getDeveloper(id) {
  const { data } = await client.get(`/catalog/developers/${id}`)
  return data
}
