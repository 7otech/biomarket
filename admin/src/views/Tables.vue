<template>
  <div>
    <div class="tabs">
      <span
        v-for="t in tables"
        :key="t.key"
        class="tab"
        :class="{ on: table === t.key }"
        @click="table = t.key; load(1)"
      >{{ t.label }}</span>
      <input v-model="q" class="q" placeholder="搜索…" @keydown.enter="load(1)" />
    </div>

    <div class="card" style="padding: 0; overflow-x: auto">
      <table class="tbl">
        <thead>
          <tr>
            <th v-for="c in columns" :key="c.key">{{ c.label }}</th>
            <th style="text-align:right">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in rows" :key="row.id">
            <td v-for="c in columns" :key="c.key" class="cell">{{ cellText(row, c.key) }}</td>
            <td class="ops">
              <span
                class="lk"
                :style="row.status === 1 ? 'color: var(--amber)' : 'color: var(--green)'"
                @click="toggleStatus(row)"
              >{{ row.status === 1 ? '停用' : '启用' }}</span>
              <span class="lk" @click="openEdit(row)">编辑</span>
              <span class="lk" style="color: var(--red)" @click="removeRow(row)">删除</span>
            </td>
          </tr>
          <tr v-if="!rows.length"><td :colspan="columns.length + 1" class="empty">暂无数据</td></tr>
        </tbody>
      </table>
    </div>
    <div class="muted" style="margin-top: 10px">共 {{ total }} 条</div>

    <!-- 编辑对话框（JSON 表单） -->
    <div v-if="editing" class="mask" @click.self="editing = null">
      <div class="dialog">
        <h3>编辑 {{ tables.find(t => t.key === table)?.label }}</h3>
        <div v-for="f in editableFields" :key="f.key" class="frow2">
          <label class="flabel">{{ f.label }}</label>
          <textarea
            v-if="f.json"
            v-model="editJson[f.key]"
            rows="3"
            class="mono"
            :placeholder="f.json"
          ></textarea>
          <input v-else v-model="editValues[f.key]" />
        </div>
        <div class="dlg-ft">
          <button class="btn sm" @click="editing = null">取消</button>
          <button class="btn primary sm" :disabled="saving" @click="save">{{ saving ? '保存中…' : '保存' }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { inject } from 'vue'
import { deleteRow, listRows, setStatus, updateRow } from '../api'

const toast = inject('toast')
const tables = [
  { key: 'developers', label: '开发者' },
  { key: 'experts', label: '专家' },
  { key: 'skills', label: '技能' },
  { key: 'connectors', label: '连接器' },
]
const table = ref('experts')
const q = ref('')
const rows = ref([])
const total = ref(0)
const page = ref(1)
const editing = ref(null)
const saving = ref(false)
const editValues = ref({})
const editJson = ref({})

const COLUMNS = {
  developers: [
    { key: 'username', label: '登录名' },
    { key: 'nickname', label: '昵称' },
    { key: 'email', label: '邮箱' },
    { key: 'status', label: '状态' },
    { key: 'registered_at', label: '注册时间' },
    { key: 'last_login_at', label: '最后登录' },
  ],
  experts: [
    { key: 'name', label: '名称' },
    { key: 'expert_type', label: '类型' },
    { key: 'domain', label: '领域' },
    { key: 'version', label: '版本' },
    { key: 'developer_name', label: '开发者' },
    { key: 'usage_count', label: '使用量' },
    { key: 'price', label: '价格' },
    { key: 'status', label: '状态' },
  ],
  skills: [
    { key: 'name', label: '名称' },
    { key: 'domain', label: '领域' },
    { key: 'version', label: '版本' },
    { key: 'developer_name', label: '开发者' },
    { key: 'usage_count', label: '使用量' },
    { key: 'price', label: '价格' },
    { key: 'status', label: '状态' },
  ],
  connectors: [
    { key: 'name', label: '名称' },
    { key: 'version', label: '版本' },
    { key: 'developer_name', label: '开发者' },
    { key: 'usage_count', label: '使用量' },
    { key: 'status', label: '状态' },
  ],
}
const EDITABLE = {
  developers: [
    { key: 'nickname', label: '昵称' },
    { key: 'real_name', label: '姓名' },
    { key: 'email', label: '邮箱' },
    { key: 'website', label: '官网' },
    { key: 'phone', label: '手机号' },
    { key: 'bio', label: '简介' },
  ],
  experts: [
    { key: 'name', label: '名称' }, { key: 'description', label: '描述' },
    { key: 'domain', label: '领域' }, { key: 'version', label: '版本' },
    { key: 'price', label: '价格' }, { key: 'expert_type', label: '类型(1/2)' },
    { key: 'tags', label: '标签', json: '["tag1","tag2"]' },
    { key: 'sample_prompts', label: '示例提示词', json: '["提示词1","提示词2"]' },
  ],
  skills: [
    { key: 'name', label: '名称' }, { key: 'description', label: '描述' },
    { key: 'domain', label: '领域' }, { key: 'version', label: '版本' },
    { key: 'price', label: '价格' },
    { key: 'tags', label: '标签', json: '["tag1","tag2"]' },
    { key: 'sample_prompts', label: '示例提示词', json: '["提示词1","提示词2"]' },
  ],
  connectors: [
    { key: 'name', label: '名称' }, { key: 'description', label: '描述' },
    { key: 'version', label: '版本' },
    { key: 'sample_prompts', label: '示例提示词', json: '["提示词1"]' },
    { key: 'config', label: '配置 JSON', json: '{"url":"http://..."}' },
  ],
}

const columns = computed(() => COLUMNS[table.value] ?? [])
const editableFields = computed(() => EDITABLE[table.value] ?? [])

function cellText(row, key) {
  const v = row[key]
  if (key === 'status') return v === 1 ? '正常' : '停用'
  if (key === 'expert_type') return v === 2 ? '专家团' : '专家'
  if (key === 'price') return v ? `¥${v}` : '免费'
  if (key.endsWith('_at')) {
    const d = v ? new Date(v) : null
    return d && !Number.isNaN(d.getTime()) ? d.toLocaleString('zh-CN') : '—'
  }
  return v ?? '—'
}

async function load(p) {
  page.value = p
  try {
    const r = await listRows(table.value, { q: q.value.trim(), page: p })
    rows.value = r.items
    total.value = r.total
  } catch {
    rows.value = []
  }
}

async function toggleStatus(row) {
  try {
    await setStatus(table.value, row.id, row.status === 1 ? 10 : 1)
    toast(row.status === 1 ? '已停用' : '已启用')
    await load(page.value)
  } catch (e) {
    toast(e?.response?.data?.detail || '操作失败')
  }
}

function openEdit(row) {
  editing.value = row
  editValues.value = {}
  editJson.value = {}
  for (const f of editableFields.value) {
    if (f.json) editJson.value[f.key] = JSON.stringify(row[f.key] ?? (f.key === 'config' ? {} : []), null, 2)
    else editValues.value[f.key] = row[f.key] ?? ''
  }
}

async function save() {
  if (saving.value) return
  saving.value = true
  const data = { ...editValues.value }
  for (const f of editableFields.value) {
    if (!f.json) continue
    try {
      data[f.key] = JSON.parse(editJson.value[f.key] || (f.key === 'config' ? '{}' : '[]'))
    } catch {
      toast(`${f.label} JSON 格式错误`)
      saving.value = false
      return
    }
  }
  for (const k of ['price']) if (k in data) data[k] = Number(data[k]) || 0
  if ('expert_type' in data) data.expert_type = Number(data.expert_type) === 2 ? 2 : 1
  try {
    await updateRow(table.value, editing.value.id, data)
    toast('已保存')
    editing.value = null
    await load(page.value)
  } catch (e) {
    toast(e?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function removeRow(row) {
  if (!confirm(`删除「${row.name || row.username}」？不可恢复。`)) return
  try {
    await deleteRow(table.value, row.id)
    toast('已删除')
    await load(page.value)
  } catch (e) {
    toast(e?.response?.data?.detail || '删除失败')
  }
}

onMounted(() => load(1))
</script>

<style scoped>
.tabs { display: flex; align-items: center; gap: 4px; border-bottom: 1px solid var(--line); margin-bottom: 14px; }
.tab { padding: 9px 14px; font-size: 13.5px; color: var(--t3); cursor: pointer; border-bottom: 2px solid transparent; }
.tab.on { color: var(--t1); border-bottom-color: var(--purple); font-weight: 580; }
.q { margin-left: auto; width: 220px; }
.tbl { width: 100%; border-collapse: collapse; }
.tbl th {
  text-align: left;
  color: var(--t4);
  font-weight: 520;
  font-size: 12px;
  padding: 10px 12px;
  border-bottom: 1px solid var(--line2);
  white-space: nowrap;
}
.tbl td { padding: 9px 12px; border-bottom: 1px solid var(--line); font-size: 12.5px; color: var(--t2); }
.cell { max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ops { text-align: right; white-space: nowrap; }
.lk { color: var(--cyan); cursor: pointer; font-size: 12px; margin-left: 10px; }
.lk:hover { text-decoration: underline; }
.mask { position: fixed; inset: 0; background: rgba(20,22,30,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; }
.dialog {
  background: var(--bg1);
  border-radius: 14px;
  padding: 22px;
  width: 560px;
  max-width: calc(100vw - 40px);
  max-height: 86vh;
  overflow-y: auto;
}
.dialog h3 { font-size: 16px; margin-bottom: 10px; }
.frow2 { display: flex; align-items: flex-start; gap: 10px; margin-bottom: 10px; }
.flabel { width: 90px; flex-shrink: 0; font-size: 12.5px; color: var(--t3); padding-top: 9px; }
.frow2 input, .frow2 textarea { flex: 1; }
.dlg-ft { display: flex; justify-content: flex-end; gap: 8px; margin-top: 8px; }
</style>
