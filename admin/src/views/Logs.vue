<template>
  <div>
    <div class="bar">
      <h2 class="pg-title">{{ isAdminLog ? '操作日志' : '登录日志' }}</h2>
      <el-input v-model="q" placeholder="搜索…" clearable style="width: 220px; margin-left: auto" @keydown.enter="load(1)" @clear="load(1)">
        <template #prefix>🔍</template>
      </el-input>
      <el-select v-if="!isAdminLog" v-model="subjectType" placeholder="全部主体" clearable style="width: 130px" @change="load(1)">
        <el-option label="开发者" value="developer" />
        <el-option label="管理员" value="admin" />
      </el-select>
    </div>

    <el-card shadow="never" class="tbl-card">
      <el-table :data="rows" stripe v-loading="loading" size="small">
        <template v-if="isAdminLog">
          <el-table-column label="时间" width="160">
            <template #default="{ row }">{{ fmt(row.created_at) }}</template>
          </el-table-column>
          <el-table-column label="管理员" prop="username" width="110" />
          <el-table-column label="动作" prop="action" width="100">
            <template #default="{ row }"><el-tag size="small" effect="plain">{{ row.action }}</el-tag></template>
          </el-table-column>
          <el-table-column label="对象" min-width="140">
            <template #default="{ row }">{{ row.target_type }}{{ row.target_id ? ` · ${row.target_id}` : '' }}</template>
          </el-table-column>
          <el-table-column label="详情" prop="detail" min-width="200" show-overflow-tooltip />
          <el-table-column label="IP" prop="ip" width="120" />
        </template>
        <template v-else>
          <el-table-column label="时间" width="160">
            <template #default="{ row }">{{ fmt(row.created_at) }}</template>
          </el-table-column>
          <el-table-column label="主体" width="90">
            <template #default="{ row }">
              <el-tag size="small" :type="row.subject_type === 'admin' ? 'danger' : 'primary'" effect="plain">
                {{ row.subject_type === 'admin' ? '管理员' : '开发者' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="用户名" prop="username" width="130" />
          <el-table-column label="结果" width="80">
            <template #default="{ row }">
              <el-tag size="small" :type="row.success ? 'success' : 'danger'" effect="light">
                {{ row.success ? '成功' : '失败' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="说明" prop="reason" min-width="160" show-overflow-tooltip />
          <el-table-column label="IP" prop="ip" width="130" />
        </template>
        <template #empty><el-empty description="暂无日志" :image-size="80" /></template>
      </el-table>
      <div class="ft">
        <span class="muted">共 {{ total }} 条</span>
        <el-pagination background layout="prev, pager, next" :page-size="size" :total="total" :current-page="page" @current-change="load" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { listAdminLogs, listLoginLogs } from '../api'

const route = useRoute()
const isAdminLog = computed(() => route.params.type !== 'login')
const q = ref('')
const subjectType = ref('')
const rows = ref([])
const total = ref(0)
const page = ref(1)
const size = 50
const loading = ref(false)

function fmt(t) {
  const d = t ? new Date(t) : null
  return d && !Number.isNaN(d.getTime()) ? d.toLocaleString('zh-CN') : '—'
}

async function load(p) {
  page.value = p
  loading.value = true
  try {
    const fn = isAdminLog.value ? listAdminLogs : listLoginLogs
    const params = { q: q.value.trim(), page: p, size }
    if (!isAdminLog.value && subjectType.value) params.subject_type = subjectType.value
    const r = await fn(params)
    rows.value = r.items
    total.value = r.total
  } catch {
    rows.value = []
  } finally {
    loading.value = false
  }
}

watch(isAdminLog, () => { q.value = ''; subjectType.value = ''; load(1) })
onMounted(() => load(1))
</script>

<style scoped>
.bar { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; }
.pg-title { font-size: 18px; font-weight: 640; color: #171a23; margin: 0; }
.tbl-card { border-radius: 14px; }
.ft { display: flex; align-items: center; justify-content: space-between; margin-top: 14px; }
.muted { font-size: 12px; color: #98a1b0; }
</style>
