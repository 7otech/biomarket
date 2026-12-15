<template>
  <div>
    <div class="bar">
      <el-tabs v-model="table" @tab-change="load(1)">
        <el-tab-pane v-for="t in tables" :key="t.key" :label="t.label" :name="t.key" />
      </el-tabs>
      <el-input
        v-model="q"
        size="default"
        placeholder="搜索…"
        clearable
        style="width: 240px"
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
        <template #empty>
          <el-empty description="暂无数据" :image-size="80" />
        </template>
      </el-table>
      <div class="ft">
        <span class="muted">共 {{ total }} 条</span>
        <el-pagination
          background
          layout="prev, pager, next"
          :page-size="size"
          :total="total"
          :current-page="page"
          @current-change="load"
        />
      </div>
    </el-card>

    <!-- 编辑对话框 -->
    <el-dialog v-model="editing" :title="`编辑 ${tables.find(t => t.key === table)?.label}`" width="620px" destroy-on-close>
      <el-form label-width="100px" label-position="left">
        <el-form-item v-for="f in editableFields" :key="f.key" :label="f.label">
          <el-input
            v-if="f.json"
            v-model="editJson[f.key]"
            type="textarea"
            :rows="3"
            :placeholder="f.json"
            style="font-family: monospace"
          />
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
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { deleteRow, listRows, setStatus, updateRow } from '../api'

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
const size = 50
const loading = ref(false)
const editing = ref(false)
const saving = ref(false)
const editRow = ref(null)
const editValues = ref({})
const editJson = ref({})

const COLUMNS = {
  developers: [
    { key: 'username', label: '登录名' },
    { key: 'nickname', label: '昵称' },
    { key: 'email', label: '邮箱', width: 160 },
    { key: 'status', label: '状态', width: 80 },
    { key: 'registered_at', label: '注册时间', width: 150 },
    { key: 'last_login_at', label: '最后登录', width: 150 },
  ],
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
    const r = await listRows(table.value, { q: q.value.trim(), page: p, size })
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
    await setStatus(table.value, row.id, row.status === 1 ? 10 : 1)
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
    await updateRow(table.value, editRow.value.id, data)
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
    await deleteRow(table.value, row.id)
    ElMessage.success('已删除')
    await load(page.value)
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '删除失败')
  }
}

onMounted(() => load(1))
</script>

<style scoped>
.bar { display: flex; align-items: flex-end; gap: 12px; margin-bottom: 14px; }
.bar :deep(.el-tabs) { flex: 1; }
.bar :deep(.el-tabs__header) { margin-bottom: 0; }
.tbl-card { border-radius: 14px; }
.ft { display: flex; align-items: center; justify-content: space-between; margin-top: 14px; }
.muted { font-size: 12px; color: #98a1b0; }
</style>
