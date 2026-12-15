<template>
  <div>
    <div class="bar">
      <h2 class="pg-title">管理员</h2>
      <el-button type="primary" style="margin-left: auto" @click="openCreate">＋ 新建管理员</el-button>
    </div>

    <el-card shadow="never" class="tbl-card">
      <el-table :data="rows" stripe v-loading="loading">
        <el-table-column label="用户名" prop="username" min-width="110" />
        <el-table-column label="昵称" prop="nickname" min-width="100" />
        <el-table-column label="邮箱" prop="email" min-width="150" show-overflow-tooltip />
        <el-table-column label="角色" width="110">
          <template #default="{ row }">
            <el-tag size="small" :type="row.role === 'super' ? 'danger' : 'info'" effect="light">{{ row.role }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="row.status === 1 ? 'success' : 'danger'" effect="light">
              {{ row.status === 1 ? '正常' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="最后登录" width="150">
          <template #default="{ row }">{{ fmt(row.last_login_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button link size="small" type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button link size="small" type="warning" @click="resetPwd(row)">重置密码</el-button>
            <el-button link size="small" :type="row.status === 1 ? 'warning' : 'success'" @click="toggleStatus(row)">
              {{ row.status === 1 ? '停用' : '启用' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新建 -->
    <el-dialog v-model="creating" title="新建管理员" width="460px" destroy-on-close>
      <el-form label-width="80px">
        <el-form-item label="用户名"><el-input v-model="createForm.username" placeholder="≥3 字符" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="createForm.password" type="password" show-password placeholder="≥6 位" /></el-form-item>
        <el-form-item label="昵称"><el-input v-model="createForm.nickname" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="createForm.email" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="createForm.role" style="width: 100%">
            <el-option label="super（超级管理员）" value="super" />
            <el-option v-for="r in roles" :key="r.code" :label="`${r.name}（${r.code}）`" :value="r.code" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="creating = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="create">创建</el-button>
      </template>
    </el-dialog>

    <!-- 编辑 -->
    <el-dialog v-model="editing" title="编辑管理员" width="460px" destroy-on-close>
      <el-form label-width="80px">
        <el-form-item label="昵称"><el-input v-model="editForm.nickname" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="editForm.email" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="editForm.role" style="width: 100%" :disabled="editRow?.username === 'admin'">
            <el-option label="super（超级管理员）" value="super" />
            <el-option v-for="r in roles" :key="r.code" :label="`${r.name}（${r.code}）`" :value="r.code" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editing = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { createAdmin, listAdmins, listRoles, resetAdminPassword, updateAdmin } from '../api'

const rows = ref([])
const roles = ref([])
const loading = ref(false)
const creating = ref(false)
const editing = ref(false)
const saving = ref(false)
const editRow = ref(null)
const createForm = ref({ username: '', password: '', nickname: '', email: '', role: 'viewer' })
const editForm = ref({ nickname: '', email: '', role: '' })

function fmt(t) {
  const d = t ? new Date(t) : null
  return d && !Number.isNaN(d.getTime()) ? d.toLocaleString('zh-CN') : '—'
}

async function load() {
  loading.value = true
  try {
    const r = await listAdmins()
    rows.value = r.items
  } catch {
    rows.value = []
  } finally {
    loading.value = false
  }
}

async function loadRoles() {
  try {
    const r = await listRoles()
    roles.value = r.items
  } catch { /* 无 RBAC 权限时角色下拉只有 super */ }
}

function openCreate() {
  createForm.value = { username: '', password: '', nickname: '', email: '', role: roles.value[0]?.code ?? 'viewer' }
  creating.value = true
}

async function create() {
  if (saving.value) return
  saving.value = true
  try {
    await createAdmin(createForm.value)
    ElMessage.success('已创建')
    creating.value = false
    await load()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '创建失败')
  } finally {
    saving.value = false
  }
}

function openEdit(row) {
  editRow.value = row
  editForm.value = { nickname: row.nickname ?? '', email: row.email ?? '', role: row.role }
  editing.value = true
}

async function saveEdit() {
  if (saving.value) return
  saving.value = true
  try {
    await updateAdmin(editRow.value.id, editForm.value)
    ElMessage.success('已保存')
    editing.value = false
    await load()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function resetPwd(row) {
  try {
    await ElMessageBox.confirm(`重置「${row.username}」的密码？`, '重置密码', { type: 'warning' })
  } catch { return }
  try {
    const r = await resetAdminPassword(row.id)
    await ElMessageBox.alert(
      `新密码：${r.new_password}\n${row.email ? '（已发送到其邮箱）' : '（无邮箱，请线下告知）'}`,
      '重置成功',
      { confirmButtonText: '我已保存' },
    )
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '重置失败')
  }
}

async function toggleStatus(row) {
  try {
    await updateAdmin(row.id, { status: row.status === 1 ? 10 : 1 })
    ElMessage.success(row.status === 1 ? '已停用' : '已启用')
    await load()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

onMounted(() => { load(); loadRoles() })
</script>

<style scoped>
.bar { display: flex; align-items: center; margin-bottom: 14px; }
.pg-title { font-size: 18px; font-weight: 640; color: #171a23; margin: 0; }
.tbl-card { border-radius: 14px; }
</style>
