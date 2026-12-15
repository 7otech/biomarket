<template>
  <div>
    <h2 class="pg-title">概览</h2>
    <div class="cards">
      <el-card v-for="c in cards" :key="c.label" shadow="never" class="stat">
        <div class="stat-icon">{{ c.icon }}</div>
        <div>
          <div class="stat-num">{{ c.value }}</div>
          <div class="stat-label">{{ c.label }}<span v-if="c.sub" class="stat-sub">（正常 {{ c.sub }}）</span></div>
        </div>
      </el-card>
    </div>

    <el-card shadow="never" style="border-radius: 14px">
      <template #header><b>最新上架</b></template>
      <el-table :data="latest" size="small">
        <el-table-column label="名称" prop="name" min-width="160" show-overflow-tooltip />
        <el-table-column label="类型" width="90">
          <template #default="{ row }">
            <el-tag size="small" effect="plain">{{ row.expert_type !== undefined ? '专家' : row.config !== undefined ? '连接器' : '技能' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="开发者" prop="developer_name" width="120" show-overflow-tooltip />
        <el-table-column label="版本" prop="version" width="80" />
        <el-table-column label="使用量" prop="usage_count" width="80" />
        <el-table-column label="上架时间" width="150">
          <template #default="{ row }">{{ fmt(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { getDashboard } from '../api'

const data = ref(null)
const latest = ref([])

const cards = computed(() => {
  const c = data.value?.counts ?? {}
  return [
    { icon: '👤', label: '开发者', value: c.developers?.total ?? '—', sub: c.developers?.active },
    { icon: '🧬', label: '专家', value: c.experts?.total ?? '—', sub: c.experts?.active },
    { icon: '⚡', label: '技能', value: c.skills?.total ?? '—', sub: c.skills?.active },
    { icon: '🔌', label: '连接器', value: c.connectors?.total ?? '—', sub: c.connectors?.active },
    { icon: '⬇', label: '累计安装', value: data.value?.downloads_total ?? '—' },
    { icon: '🛡', label: '管理员', value: c.admins?.total ?? '—' },
  ]
})

function fmt(t) {
  const d = t ? new Date(t) : null
  return d && !Number.isNaN(d.getTime()) ? d.toLocaleString('zh-CN') : '—'
}

onMounted(async () => {
  try {
    data.value = await getDashboard()
    latest.value = data.value.latest_items ?? []
  } catch { /* 无权限时保持空态 */ }
})
</script>

<style scoped>
.pg-title { font-size: 18px; font-weight: 640; color: #171a23; margin: 0 0 16px; }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 12px; margin-bottom: 16px; }
.stat { border-radius: 14px; }
.stat :deep(.el-card__body) { display: flex; align-items: center; gap: 12px; padding: 16px; }
.stat-icon { font-size: 26px; }
.stat-num { font-size: 22px; font-weight: 700; color: #171a23; }
.stat-label { font-size: 12px; color: #98a1b0; }
.stat-sub { font-weight: 400; }
</style>
