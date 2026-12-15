<template>
  <div>
    <div class="bar">
      <h2 class="pg-title">概览</h2>
    </div>

    <div class="cards">
      <div v-for="c in cards" :key="c.label" class="stat">
        <span class="stat-icon" :style="{ background: c.bg, color: c.fg }">
          <svg viewBox="0 0 24 24" v-html="c.icon"></svg>
        </span>
        <div class="stat-txt">
          <div class="stat-num">{{ c.value }}</div>
          <div class="stat-label">{{ c.label }}<span v-if="c.sub != null" class="stat-sub">（正常 {{ c.sub }}）</span></div>
        </div>
      </div>
    </div>

    <el-card shadow="never" class="tbl-card">
      <template #header><b>最新上架</b></template>
      <el-table :data="latest" size="default">
        <el-table-column label="名称" prop="name" min-width="160" show-overflow-tooltip />
        <el-table-column label="类型" width="90">
          <template #default="{ row }">
            <el-tag size="small" effect="plain">{{ row.expert_type !== undefined ? '专家' : row.config !== undefined ? '连接器' : '技能' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="开发者" prop="developer_name" width="120" show-overflow-tooltip />
        <el-table-column label="版本" prop="version" width="80" />
        <el-table-column label="使用量" prop="usage_count" width="80" />
        <el-table-column label="上架时间" width="160">
          <template #default="{ row }">{{ fmt(row.created_at) }}</template>
        </el-table-column>
        <template #empty><el-empty description="暂无数据" :image-size="80" /></template>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { getDashboard } from '../api'

const data = ref(null)
const latest = ref([])

const ICONS = {
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  flask: '<path d="M9 3h6"/><path d="M10 3v5.2L4.9 17.6A2 2 0 0 0 6.7 20.6h10.6a2 2 0 0 0 1.8-3L14 8.2V3"/><path d="M7.5 14h9"/>',
  bolt: '<path d="M13 2 4.5 13.5H11l-1.5 8.5L18.5 10.5H12L13 2z"/>',
  plug: '<path d="M9 7V2.5M15 7V2.5"/><path d="M7 7h10v4.5a5 5 0 0 1-10 0V7z"/><path d="M12 16.5V22"/>',
  down: '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
  shield: '<path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/>',
}

const cards = computed(() => {
  const c = data.value?.counts ?? {}
  return [
    { icon: ICONS.users, label: '开发者', value: c.developers?.total ?? '—', sub: c.developers?.active, bg: '#f0ebff', fg: '#7c5cfc' },
    { icon: ICONS.flask, label: '专家', value: c.experts?.total ?? '—', sub: c.experts?.active, bg: '#fdf3e3', fg: '#b45309' },
    { icon: ICONS.bolt, label: '技能', value: c.skills?.total ?? '—', sub: c.skills?.active, bg: '#e7f6f9', fg: '#0e94b5' },
    { icon: ICONS.plug, label: '连接器', value: c.connectors?.total ?? '—', sub: c.connectors?.active, bg: '#e8f7f0', fg: '#0e9f6e' },
    { icon: ICONS.down, label: '累计安装', value: data.value?.downloads_total ?? '—', bg: '#f3f4f8', fg: '#4a5162' },
    { icon: ICONS.shield, label: '管理员', value: c.admins?.total ?? '—', bg: '#fdecec', fg: '#dc2626' },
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
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(190px, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}
.stat {
  display: flex;
  align-items: center;
  gap: 12px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 16px;
  transition: box-shadow 0.18s ease, transform 0.18s ease;
}
.stat:hover { box-shadow: 0 6px 20px rgba(23, 26, 35, 0.07); transform: translateY(-1px); }
.stat-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 11px;
  flex-shrink: 0;
}
.stat-icon svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.stat-txt { min-width: 0; }
.stat-num { font-size: 22px; font-weight: 700; color: var(--ink); line-height: 1.2; }
.stat-label { font-size: 12px; color: var(--ink-3); white-space: nowrap; }
.stat-sub { font-weight: 400; }
</style>
