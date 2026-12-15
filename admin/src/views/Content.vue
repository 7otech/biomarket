<template>
  <div>
    <div class="bar">
      <h2 class="pg-title">{{ kindLabel }}</h2>
      <el-input
        v-model="q"
        placeholder="搜索名称/开发者…"
        clearable
        style="width: 240px; margin-left: auto"
        @keydown.enter="load(1)"
        @clear="load(1)"
      >
        <template #prefix>🔍</template>
      </el-input>
    </div>

    <el-card shadow="never" class="tbl-card">
      <el-table :data="rows" stripe style="width: 100%" v-loading="loading">
        <el-table-column
          v-for="c in columns"
          :key="c.key"
          :label="c.label"
          :min-width="c.width || 110"
          show-overflow-tooltip
        >
          <template #default="{ row }">
            <el-tag v-if="c.key === 'status'" size="small" :type="row.status === 1 ? 'success' : 'danger'" effect="light">
              {{ row.status === 1 ? '正常' : '停用' }}
            </el-tag>
            <el-tag v-else-if="c.key === 'expert_type'" size="small" :type="row.expert_type === 2 ? 'warning' : 'info'" effect="light">
              {{ row.expert_type === 2 ? '专家团' : '专家' }}
            </el-tag>
            <span v-else-if="c.key === 'price'" :style="{ color: row.price ? '#d97706' : '#059669', fontWeight: 600 }">
              {{ row.price ? `¥${row.price}` : '免费' }}
            </span>
            <span v-else>{{ cellText(row, c.key) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="170" fixed="right">
          <template #default="{ row }">
            <el-button link size="small" :type="row.status === 1 ? 'warning' : 'success'" @click="toggleStatus(row)">
              {{ row.status === 1 ? '停用' : '启用' }}
            </el-button>
            <el-button link size="small" type="primary" @click="openEdit(row)">编辑</el-button>
            <el-popconfirm title="确认删除？不可恢复" @confirm="removeRow(row)">
              <template #reference>
                <el-button link size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无数据" :image-size="80" /></template>
      </el-table>
      <div class="ft">
        <span class="muted">共 {{ total }} 条</span>
        <el-pagination background layout="prev, pager, next" :page-size="size" :total="total" :current-page="page" @current-change="load" />
      </div>
    </el-card>

    <el-dialog v-model="editing" :title="`编辑 ${kindLabel}`" width="620px" destroy-on-close>
      <el-form label-width="100px" label-position="left">
        <el-form-item v-for="f in editableFields" :key="f.key" :label="f.label">
          <el-input v-if="f.json" v-model="editJson[f.key]" type="textarea" :rows="3" :placeholder="f.json" style="font-family: monospace" />
          <el-input v-else v-model="editValues[f.key]" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editing = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { deleteRow, listRows, setStatus, updateRow } from '../api'

const route = useRoute()
const kind = computed(() => (['experts', 'skills', 'connectors'].includes(route.params.kind) ? route.params.kind : 'experts'))
const kindLabel = computed(() => ({ experts: '专家', skills: '技能', connectors: '连接器' }[kind.value]))

const q = ref('')
const rows = ref([])
const total = ref(0)
const page = ref(1)
const size = 50
const loading = ref(false)
const editing = ref(false)
const saving = ref(false)
const editRow = ref(null)
const editValues = ref({})
const editJson = ref({})

const COLUMNS = {
  experts: [
    { key: 'name', label: '名称', width: 150 },
    { key: 'expert_type', label: '类型', width: 80 },
    { key: 'domain', label: '领域', width: 90 },
    { key: 'version', label: '版本', width: 70 },
    { key: 'developer_name', label: '开发者' },
    { key: 'usage_count', label: '使用量', width: 80 },
    { key: 'price', label: '价格', width: 80 },
    { key: 'status', label: '状态', width: 80 },
  ],
  skills: [
    { key: 'name', label: '名称', width: 160 },
    { key: 'domain', label: '领域', width: 90 },
    { key: 'version', label: '版本', width: 70 },
    { key: 'developer_name', label: '开发者' },
    { key: 'usage_count', label: '使用量', width: 80 },
    { key: 'price', label: '价格', width: 80 },
    { key: 'status', label: '状态', width: 80 },
  ],
  connectors: [
    { key: 'name', label: '名称', width: 160 },
    { key: 'version', label: '版本', width: 70 },
    { key: 'developer_name', label: '开发者' },
    { key: 'usage_count', label: '使用量', width: 80 },
    { key: 'status', label: '状态', width: 80 },
  ],
}
const EDITABLE = {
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

const columns = computed(() => COLUMNS[kind.value] ?? [])
const editableFields = computed(() => EDITABLE[kind.value] ?? [])

function cellText(row, key) {
  const v = row[key]
  if (key.endsWith('_at')) {
    const d = v ? new Date(v) : null
    return d && !Number.isNaN(d.getTime()) ? d.toLocaleString('zh-CN') : '—'
  }
  return v ?? '—'
}

async function load(p) {
  page.value = p
  loading.value = true
  try {
    const r = await listRows(kind.value, { q: q.value.trim(), page: p, size })
    rows.value = r.items
    total.value = r.total
  } catch {
    rows.value = []
  } finally {
    loading.value = false
  }
}

async function toggleStatus(row) {
  try {
    await setStatus(kind.value, row.id, row.status === 1 ? 10 : 1)
    ElMessage.success(row.status === 1 ? '已停用' : '已启用')
    await load(page.value)
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

function openEdit(row) {
  editRow.value = row
  editValues.value = {}
  editJson.value = {}
  for (const f of editableFields.value) {
    if (f.json) editJson.value[f.key] = JSON.stringify(row[f.key] ?? (f.key === 'config' ? {} : []), null, 2)
    else editValues.value[f.key] = row[f.key] ?? ''
  }
  editing.value = true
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
      ElMessage.error(`${f.label} JSON 格式错误`)
      saving.value = false
      return
    }
  }
  for (const k of ['price']) if (k in data) data[k] = Number(data[k]) || 0
  if ('expert_type' in data) data.expert_type = Number(data.expert_type) === 2 ? 2 : 1
  try {
    await updateRow(kind.value, editRow.value.id, data)
    ElMessage.success('已保存')
    editing.value = false
    await load(page.value)
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function removeRow(row) {
  try {
    await deleteRow(kind.value, row.id)
    ElMessage.success('已删除')
    await load(page.value)
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '删除失败')
  }
}

watch(kind, () => load(1))
onMounted(() => load(1))
</script>

<style scoped>
.bar { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.pg-title { font-size: 18px; font-weight: 640; color: #171a23; margin: 0; }
.tbl-card { border-radius: 14px; }
.ft { display: flex; align-items: center; justify-content: space-between; margin-top: 14px; }
.muted { font-size: 12px; color: #98a1b0; }
</style>
