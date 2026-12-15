<template>
  <div>
    <div class="bar">
      <h2 class="pg-title">角色权限</h2>
      <el-button type="primary" style="margin-left: auto" @click="openEdit(null)">＋ 新建角色</el-button>
    </div>

    <el-card shadow="never" class="tbl-card">
      <el-table :data="rows" stripe v-loading="loading">
        <el-table-column label="角色码" prop="code" width="110" />
        <el-table-column label="名称" prop="name" width="110" />
        <el-table-column label="描述" prop="description" min-width="180" show-overflow-tooltip />
        <el-table-column label="权限" min-width="240">
          <template #default="{ row }">
            <el-tag v-for="p in row.permissions" :key="p" size="small" effect="plain" style="margin: 2px 4px 2px 0">{{ p }}</el-tag>
            <el-tag v-if="row.code === 'super'" size="small" type="danger" effect="light">全部权限</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="内置" width="70">
          <template #default="{ row }">
            <el-tag v-if="row.is_builtin" size="small" type="info" effect="plain">内置</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button link size="small" type="primary" @click="openEdit(row)">编辑</el-button>
            <el-popconfirm v-if="!row.is_builtin" title="确认删除该角色？" @confirm="remove(row)">
              <template #reference><el-button link size="small" type="danger">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新建/编辑角色 -->
    <el-dialog v-model="editing" :title="editRow?.id ? '编辑角色' : '新建角色'" width="560px" destroy-on-close>
      <el-form label-width="80px">
        <el-form-item label="角色码"><el-input v-model="form.code" :disabled="!!editRow?.id" placeholder="英文小写，如 ops" /></el-form-item>
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" /></el-form-item>
        <el-form-item label="权限">
          <div class="perm-box">
            <div v-for="g in catalog" :key="g.group" class="perm-grp">
              <div class="perm-grp-t">{{ g.group }}</div>
              <el-checkbox
                v-for="p in g.items"
                :key="p.code"
                :model-value="form.permissions.includes(p.code)"
                @change="(v) => togglePerm(p.code, v)"
              >{{ p.label }}<span class="perm-code">{{ p.code }}</span></el-checkbox>
            </div>
          </div>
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
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { createRole, deleteRole, getPermCatalog, listRoles, updateRole } from '../api'

const rows = ref([])
const catalog = ref([])
const loading = ref(false)
const editing = ref(false)
const saving = ref(false)
const editRow = ref(null)
const form = ref({ code: '', name: '', description: '', permissions: [] })

async function load() {
  loading.value = true
  try {
    const r = await listRoles()
    rows.value = r.items
  } catch {
    rows.value = []
  } finally {
    loading.value = false
  }
}

async function loadCatalog() {
  try {
    const r = await getPermCatalog()
    catalog.value = r.groups
  } catch { /* ignore */ }
}

function openEdit(row) {
  editRow.value = row
  form.value = row
    ? { code: row.code, name: row.name, description: row.description ?? '', permissions: [...(row.permissions ?? [])] }
    : { code: '', name: '', description: '', permissions: [] }
  editing.value = true
}

function togglePerm(code, checked) {
  const set = new Set(form.value.permissions)
  if (checked) set.add(code)
  else set.delete(code)
  form.value.permissions = [...set]
}

async function save() {
  if (saving.value) return
  saving.value = true
  try {
    if (editRow.value?.id) await updateRole(editRow.value.id, form.value)
    else await createRole(form.value)
    ElMessage.success('已保存')
    editing.value = false
    await load()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  try {
    await deleteRole(row.id)
    ElMessage.success('已删除')
    await load()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '删除失败')
  }
}

onMounted(() => { load(); loadCatalog() })
</script>

<style scoped>
.bar { display: flex; align-items: center; margin-bottom: 14px; }
.pg-title { font-size: 18px; font-weight: 640; color: #171a23; margin: 0; }
.tbl-card { border-radius: 14px; }
.perm-box { border: 1px solid #e7e9f0; border-radius: 10px; padding: 10px 14px; width: 100%; max-height: 300px; overflow-y: auto; }
.perm-grp { margin-bottom: 8px; }
.perm-grp-t { font-size: 12px; font-weight: 620; color: #4a5162; margin-bottom: 2px; }
.perm-code { font-size: 11px; color: #98a1b0; margin-left: 6px; font-family: monospace; }
</style>
