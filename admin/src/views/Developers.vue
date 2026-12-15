<template>
  <div>
    <div class="bar">
      <h2 class="pg-title">开发者</h2>
      <el-input v-model="q" placeholder="搜索登录名/昵称…" clearable style="width: 240px; margin-left: auto" @keydown.enter="load(1)" @clear="load(1)">
        <template #prefix>🔍</template>
      </el-input>
    </div>

    <el-card shadow="never" class="tbl-card">
      <el-table :data="rows" stripe v-loading="loading">
        <el-table-column label="登录名" prop="username" min-width="110" show-overflow-tooltip />
        <el-table-column label="昵称" prop="nickname" min-width="100" show-overflow-tooltip />
        <el-table-column label="姓名" prop="real_name" min-width="90" show-overflow-tooltip />
        <el-table-column label="邮箱" prop="email" min-width="150" show-overflow-tooltip />
        <el-table-column label="手机号" prop="phone" min-width="100" show-overflow-tooltip />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="row.status === 1 ? 'success' : 'danger'" effect="light">
              {{ row.status === 1 ? '正常' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="注册时间" width="150">
          <template #default="{ row }">{{ fmt(row.registered_at) }}</template>
        </el-table-column>
        <el-table-column label="最后登录" width="150">
          <template #default="{ row }">{{ fmt(row.last_login_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button link size="small" type="warning" @click="resetPwd(row)">重置密码</el-button>
            <el-button link size="small" :type="row.status === 1 ? 'warning' : 'success'" @click="toggleStatus(row)">
              {{ row.status === 1 ? '停用' : '启用' }}
            </el-button>
            <el-button link size="small" type="primary" @click="openEdit(row)">编辑</el-button>
            <el-popconfirm title="确认删除该开发者？其作品不随删" @confirm="removeRow(row)">
              <template #reference><el-button link size="small" type="danger">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无开发者" :image-size="80" /></template>
      </el-table>
      <div class="ft"><span class="muted">共 {{ total }} 条</span></div>
    </el-card>

    <el-dialog v-model="editing" title="编辑开发者" width="520px" destroy-on-close>
      <el-form label-width="80px">
        <el-form-item label="昵称"><el-input v-model="editValues.nickname" /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="editValues.real_name" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="editValues.email" /></el-form-item>
        <el-form-item label="官网"><el-input v-model="editValues.website" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="editValues.phone" /></el-form-item>
        <el-form-item label="简介"><el-input v-model="editValues.bio" type="textarea" :rows="3" /></el-form-item>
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
import { ElMessage, ElMessageBox } from 'element-plus'
import { deleteRow, listRows, resetDeveloperPassword, setStatus, updateRow } from '../api'

const q = ref('')
const rows = ref([])
const total = ref(0)
const loading = ref(false)
const editing = ref(false)
const saving = ref(false)
const editRow = ref(null)
const editValues = ref({})

function fmt(t) {
  const d = t ? new Date(t) : null
  return d && !Number.isNaN(d.getTime()) ? d.toLocaleString('zh-CN') : '—'
}

async function load(p = 1) {
  loading.value = true
  try {
    const r = await listRows('developers', { q: q.value.trim(), page: p })
    rows.value = r.items
    total.value = r.total
  } catch {
    rows.value = []
  } finally {
    loading.value = false
  }
}

async function resetPwd(row) {
  try {
    await ElMessageBox.confirm(`重置「${row.username}」的密码？新密码将生成并显示一次。`, '重置密码', { type: 'warning' })
  } catch { return }
  try {
    const r = await resetDeveloperPassword(row.id)
    await ElMessageBox.alert(
      `新密码：${r.new_password}\n${r.mailed ? '（已同步发送到其注册邮箱）' : '（未配置邮箱或未发送，请线下告知）'}`,
      '重置成功',
      { confirmButtonText: '我已保存' },
    )
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '重置失败')
  }
}

async function toggleStatus(row) {
  try {
    await setStatus('developers', row.id, row.status === 1 ? 10 : 1)
    ElMessage.success(row.status === 1 ? '已停用' : '已启用')
    await load()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

function openEdit(row) {
  editRow.value = row
  editValues.value = {
    nickname: row.nickname ?? '', real_name: row.real_name ?? '', email: row.email ?? '',
    website: row.website ?? '', phone: row.phone ?? '', bio: row.bio ?? '',
  }
  editing.value = true
}

async function save() {
  if (saving.value) return
  saving.value = true
  try {
    await updateRow('developers', editRow.value.id, editValues.value)
    ElMessage.success('已保存')
    editing.value = false
    await load()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function removeRow(row) {
  try {
    await deleteRow('developers', row.id)
    ElMessage.success('已删除')
    await load()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '删除失败')
  }
}

onMounted(() => load())
</script>

<style scoped>
.bar { display: flex; align-items: center; margin-bottom: 14px; }
.pg-title { font-size: 18px; font-weight: 640; color: #171a23; margin: 0; }
.tbl-card { border-radius: 14px; }
.ft { margin-top: 12px; }
.muted { font-size: 12px; color: #98a1b0; }
</style>
