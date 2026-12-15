<template>
  <div v-if="data" class="pt-5">
    <router-link to="/" class="text-[13px] text-ink-3 hover:text-brand">‹ 返回市场</router-link>

    <!-- 开发者名片 -->
    <div class="mt-3 flex flex-wrap items-center gap-4 rounded-2xl border border-line bg-white p-6 shadow-sm">
      <span class="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-violet-50 text-2xl">👤</span>
      <div class="min-w-0 flex-1 basis-56">
        <h1 class="text-xl font-bold">{{ dev.nickname || dev.username }}</h1>
        <div class="mt-1 flex flex-wrap gap-3 text-[13px] text-ink-3">
          <span>@{{ dev.username }}</span>
          <span v-if="dev.website">🌐 <a :href="dev.website" target="_blank" class="text-brand hover:underline">{{ dev.website }}</a></span>
          <span>注册于 {{ fmt(dev.registered_at) }}</span>
        </div>
        <p v-if="dev.bio" class="mt-2 text-[14px] leading-relaxed text-ink-2">{{ dev.bio }}</p>
      </div>
      <div class="flex shrink-0 gap-6 text-center max-sm:w-full max-sm:justify-around max-sm:border-t max-sm:border-line max-sm:pt-4">
        <div>
          <div class="text-xl font-bold text-brand">{{ totalItems }}</div>
          <div class="text-[12.5px] text-ink-3">作品</div>
        </div>
        <div>
          <div class="text-xl font-bold text-brand">{{ totalDownloads }}</div>
          <div class="text-[12.5px] text-ink-3">累计安装</div>
        </div>
      </div>
    </div>

    <!-- 作品分组 -->
    <template v-for="g in groups" :key="g.key">
      <h2 v-if="data.items[g.key]?.length" class="mb-3 mt-6 text-sm font-semibold text-ink-2">
        {{ g.icon }} {{ g.label }}（{{ data.items[g.key].length }}）
      </h2>
      <div v-if="data.items[g.key]?.length" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <div
          v-for="it in data.items[g.key]"
          :key="it.id"
          class="group cursor-pointer rounded-2xl border border-line bg-white p-5 transition hover:-translate-y-0.5 hover:border-brand hover:shadow-lg hover:shadow-brand/10"
          @click="$router.push(`/item/${g.key}/${it.slug}`)"
        >
          <div class="flex items-center gap-2">
            <b class="min-w-0 flex-1 truncate text-[15px] font-semibold group-hover:text-brand">{{ it.name }}</b>
            <span class="rounded-full bg-violet-50 px-2 py-0.5 text-[12px] font-semibold text-brand">v{{ it.version }}</span>
            <span v-if="it.expert_type === 2" class="rounded-full bg-amber-50 px-2 py-0.5 text-[12px] font-semibold text-amber-700">专家团</span>
          </div>
          <p class="mt-2 line-clamp-2 min-h-9 text-[13px] leading-relaxed text-ink-3">{{ it.description || '暂无描述' }}</p>
          <div class="mt-3 flex items-center border-t border-line pt-3 text-[12.5px] text-ink-3">
            <span>⬇ {{ it.usage_count }}</span>
            <span class="ml-auto font-semibold" :class="it.price ? 'text-amber-600' : 'text-emerald-600'">
              {{ it.price ? `¥${it.price}` : '免费' }}
            </span>
          </div>
        </div>
      </div>
    </template>
    <div v-if="!totalItems" class="py-16 text-center text-sm text-ink-3">该开发者还没有上架作品</div>
  </div>
  <div v-else-if="failed" class="py-20 text-center">
    <div class="text-4xl">😕</div>
    <div class="mt-3 text-[15px] font-semibold text-ink-2">开发者不存在或已停用</div>
    <router-link to="/" class="mt-2 inline-block text-[13px] text-brand hover:underline">‹ 返回市场</router-link>
  </div>
  <div v-else class="py-20 text-center text-sm text-ink-3">加载中…</div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getDeveloper } from '../api'

const route = useRoute()
const data = ref(null)
const failed = ref(false)

const groups = [
  { key: 'experts', label: '专家', icon: '🧬' },
  { key: 'skills', label: '技能', icon: '⚡' },
  { key: 'connectors', label: '连接器', icon: '🔌' },
]

const dev = computed(() => data.value?.developer ?? {})
const totalItems = computed(() =>
  groups.reduce((n, g) => n + (data.value?.items?.[g.key]?.length ?? 0), 0))
const totalDownloads = computed(() =>
  groups.reduce((n, g) => n + (data.value?.items?.[g.key] ?? []).reduce((s, x) => s + (x.usage_count || 0), 0), 0))

function fmt(t) {
  const d = t ? new Date(t) : null
  return d && !Number.isNaN(d.getTime()) ? d.toLocaleDateString('zh-CN') : '—'
}

onMounted(async () => {
  try {
    data.value = await getDeveloper(route.params.id)
  } catch {
    data.value = null
    failed.value = true
  }
})
</script>
