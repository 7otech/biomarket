<template>
  <div>
    <!-- Hero（深色品牌带） -->
    <div class="brand-band">
      <div class="mx-auto max-w-6xl px-5 pb-12 pt-14 text-center sm:pb-16 sm:pt-20">
        <div class="text-[12.5px] font-semibold uppercase tracking-[0.3em] text-white/40">
          BioAgent OS · Marketplace
        </div>
        <h1 class="mt-4 text-[28px] font-bold leading-snug tracking-tight text-white sm:text-[42px] sm:leading-[1.2]">
          发现<span class="text-brand-light">专家</span>、<span class="text-brand-light">技能</span>与<span class="text-brand-light">连接器</span>
        </h1>
        <p class="mt-3 text-sm text-white/55">BioAgent OS 能力市场 —— 一键安装到你的平台</p>
        <div class="mx-auto mt-8 flex max-w-xl items-center gap-2 rounded-full bg-white px-5 py-3 shadow-lg shadow-black/25 transition focus-within:ring-2 focus-within:ring-brand-light/70">
          <span class="text-ink-3">🔍</span>
          <input
            v-model="q"
            class="w-full bg-transparent text-sm outline-none placeholder:text-ink-3"
            placeholder="搜索名称 / 描述 / 开发者…"
            @keydown.enter="load(1)"
          />
        </div>
      </div>
    </div>

    <!-- Tabs + 领域筛选 -->
    <div class="no-scrollbar mb-5 mt-6 flex items-center gap-1 overflow-x-auto border-b border-line">
      <button
        v-for="t in tabs"
        :key="t.key"
        class="-mb-px shrink-0 whitespace-nowrap border-b-2 px-4 py-2.5 text-[14px] font-medium transition"
        :class="kind === t.key ? 'border-brand text-ink' : 'border-transparent text-ink-3 hover:text-ink-2'"
        @click="kind = t.key; load(1)"
      >{{ t.label }}</button>
      <select
        v-model="domain"
        class="ml-auto shrink-0 rounded-lg border border-line bg-white px-3 py-1.5 text-[13px] text-ink-2 outline-none focus:border-brand"
        @change="load(1)"
      >
        <option value="">全部领域</option>
        <option v-for="d in domains" :key="d" :value="d">{{ d }}</option>
      </select>
    </div>

    <!-- 列表 -->
    <div v-if="loading" class="py-20 text-center text-sm text-ink-3">加载中…</div>
    <div v-else-if="!items.length" class="py-20 text-center">
      <div class="text-4xl">📦</div>
      <div class="mt-3 text-[15px] font-semibold text-ink-2">暂无{{ tabs.find(t => t.key === kind)?.label }}</div>
      <div class="mt-1 text-[13px] text-ink-3">开发者入驻后即可上传作品</div>
    </div>
    <div v-else class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="it in items"
        :key="it.id"
        class="group cursor-pointer rounded-2xl border border-line bg-white p-5 transition duration-200 hover:-translate-y-0.5 hover:border-brand hover:shadow-lg hover:shadow-brand/10"
        @click="$router.push(`/item/${kind}/${it.slug}`)"
      >
        <div class="flex items-center gap-2.5">
          <span class="flex h-10 w-10 items-center justify-center rounded-xl text-xl"
            :class="{ 'bg-violet-50': kind === 'experts', 'bg-amber-50': kind === 'skills', 'bg-cyan-50': kind === 'connectors' }"
          >{{ kindIcon }}</span>
          <div class="min-w-0 flex-1">
            <div class="truncate text-[15px] font-semibold group-hover:text-brand">{{ it.name }}</div>
            <div class="text-[12.5px] text-ink-3">v{{ it.version }}</div>
          </div>
          <span v-if="kind === 'experts' && it.expert_type === 2" class="rounded-full bg-amber-50 px-2 py-0.5 text-[12px] font-semibold text-amber-700">专家团</span>
        </div>
        <p class="mt-3 line-clamp-2 min-h-9 text-[13px] leading-relaxed text-ink-3">{{ it.description || '暂无描述' }}</p>
        <div class="mt-3 flex flex-wrap gap-1.5">
          <span v-if="it.domain" class="rounded-full bg-cyan-50 px-2 py-0.5 text-[12px] font-medium text-cyan-700">{{ it.domain }}</span>
          <span v-for="t in (it.tags || []).slice(0, 3)" :key="t" class="rounded-full bg-bg-soft px-2 py-0.5 text-[12px] text-ink-3">{{ t }}</span>
        </div>
        <div class="mt-3 flex items-center gap-3 border-t border-line pt-3 text-[12.5px] text-ink-3">
          <span class="truncate">👤 {{ it.developer_name || '匿名' }}</span>
          <span>⬇ {{ it.usage_count }}</span>
          <span class="ml-auto font-semibold" :class="it.price ? 'text-amber-600' : 'text-emerald-600'">
            {{ it.price ? `¥${it.price}` : '免费' }}
          </span>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div v-if="total > size" class="mt-8 flex items-center justify-center gap-4 text-[13px] text-ink-3">
      <button
        class="rounded-lg border border-line bg-white px-3 py-1.5 transition hover:border-brand hover:text-brand disabled:opacity-40"
        :disabled="page <= 1"
        @click="load(page - 1)"
      >‹ 上一页</button>
      <span>第 {{ page }} / {{ Math.ceil(total / size) }} 页 · 共 {{ total }} 个</span>
      <button
        class="rounded-lg border border-line bg-white px-3 py-1.5 transition hover:border-brand hover:text-brand disabled:opacity-40"
        :disabled="page * size >= total"
        @click="load(page + 1)"
      >下一页 ›</button>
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
