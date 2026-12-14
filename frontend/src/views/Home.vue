<template>
  <div>
    <div class="hero">
      <h1>发现专家、技能与连接器</h1>
      <p class="muted">BioAgent OS 能力市场 —— 一键安装到你的平台</p>
      <input
        v-model="q"
        class="search"
        placeholder="搜索名称 / 描述 / 开发者…"
        @keydown.enter="load(1)"
      />
    </div>

    <div class="tabs">
      <span
        v-for="t in tabs"
        :key="t.key"
        class="tab"
        :class="{ on: kind === t.key }"
        @click="kind = t.key; load(1)"
      >{{ t.label }}</span>
      <select v-model="domain" class="domain-sel" @change="load(1)">
        <option value="">全部领域</option>
        <option v-for="d in domains" :key="d" :value="d">{{ d }}</option>
      </select>
    </div>

    <div v-if="loading" class="empty"><div class="t">加载中…</div></div>
    <div v-else-if="!items.length" class="empty">
      <div class="t">暂无{{ tabs.find(t => t.key === kind)?.label }}</div>
      <div class="muted">开发者入驻后即可上传作品</div>
    </div>
    <div v-else class="grid">
      <div
        v-for="it in items"
        :key="it.id"
        class="card item"
        @click="$router.push(`/item/${kind}/${it.slug}`)"
      >
        <div class="item-hd">
          <span class="item-icon">{{ kindIcon }}</span>
          <b class="item-name">{{ it.name }}</b>
          <span class="tag purple">v{{ it.version }}</span>
        </div>
        <div class="item-desc">{{ it.description || '暂无描述' }}</div>
        <div class="item-tags">
          <span v-if="it.domain" class="tag cyan">{{ it.domain }}</span>
          <span v-for="t in (it.tags || []).slice(0, 3)" :key="t" class="tag">{{ t }}</span>
          <span v-if="kind === 'experts' && it.expert_type === 2" class="tag amber">专家团</span>
        </div>
        <div class="item-ft">
          <span class="muted">👤 {{ it.developer_name || '匿名' }}</span>
          <span class="muted">⬇ {{ it.usage_count }}</span>
          <span class="price" :class="{ free: !it.price }">{{ it.price ? `¥${it.price}` : '免费' }}</span>
        </div>
      </div>
    </div>

    <div v-if="total > size" class="pager">
      <button class="btn sm" :disabled="page <= 1" @click="load(page - 1)">‹ 上一页</button>
      <span class="muted">第 {{ page }} / {{ Math.ceil(total / size) }} 页 · 共 {{ total }} 个</span>
      <button class="btn sm" :disabled="page * size >= total" @click="load(page + 1)">下一页 ›</button>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { listCatalog } from '../api'

const tabs = [
  { key: 'experts', label: '🧬 专家' },
  { key: 'skills', label: '⚡ 技能' },
  { key: 'connectors', label: '🔌 连接器' },
]
const kind = ref('experts')
const q = ref('')
const domain = ref('')
const items = ref([])
const loading = ref(false)
const page = ref(1)
const size = 24
const total = ref(0)

const kindIcon = computed(() => ({ experts: '🧬', skills: '⚡', connectors: '🔌' }[kind.value]))
const domains = computed(() => [...new Set(items.value.map((x) => x.domain).filter(Boolean))].sort())

async function load(p) {
  page.value = p
  loading.value = true
  try {
    const r = await listCatalog(kind.value, { q: q.value.trim(), domain: domain.value, page: p, size })
    items.value = r.items
    total.value = r.total
  } catch {
    items.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

onMounted(() => load(1))
</script>

<style scoped>
.hero { text-align: center; padding: 30px 0 26px; }
.hero h1 { font-size: 26px; font-weight: 660; margin-bottom: 8px; }
.hero .muted { margin-bottom: 18px; }
.search {
  width: 100%;
  max-width: 520px;
  padding: 12px 18px;
  font-size: 14px;
  border-radius: 99px;
}
.tabs {
  display: flex;
  align-items: center;
  gap: 4px;
  border-bottom: 1px solid var(--line);
  margin-bottom: 18px;
}
.tab {
  padding: 9px 14px;
  font-size: 13.5px;
  color: var(--t3);
  cursor: pointer;
  border-bottom: 2px solid transparent;
}
.tab.on { color: var(--t1); border-bottom-color: var(--purple); font-weight: 580; }
.domain-sel { margin-left: auto; width: 140px; }
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 14px;
}
.item { cursor: pointer; display: flex; flex-direction: column; gap: 8px; }
.item-hd { display: flex; align-items: center; gap: 8px; }
.item-icon { font-size: 20px; }
.item-name { font-size: 15px; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.item-desc {
  font-size: 12.5px;
  color: var(--t3);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 36px;
}
.item-tags { display: flex; gap: 6px; flex-wrap: wrap; }
.item-ft {
  display: flex;
  align-items: center;
  gap: 14px;
  border-top: 1px solid var(--line);
  padding-top: 8px;
}
.price { margin-left: auto; font-size: 12.5px; color: var(--amber); font-weight: 600; }
.price.free { color: var(--green); }
.pager {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  margin-top: 22px;
}
</style>
