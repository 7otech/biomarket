<template>
  <div v-if="item" class="flex flex-col gap-4 pt-5">
    <router-link to="/" class="text-[13px] text-ink-3 hover:text-brand">‹ 返回市场</router-link>

    <!-- 头部卡片 -->
    <div class="rounded-2xl border border-line bg-white p-6 shadow-sm">
      <div class="flex flex-wrap items-start gap-4">
        <span
          class="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl text-3xl"
          :class="{ 'bg-violet-50': kind === 'experts', 'bg-amber-50': kind === 'skills', 'bg-cyan-50': kind === 'connectors' }"
        >{{ kindIcon }}</span>
        <div class="min-w-0 flex-1 basis-60">
          <div class="flex flex-wrap items-center gap-2">
            <h1 class="text-xl font-bold tracking-tight">{{ item.name }}</h1>
            <span class="rounded-full bg-violet-50 px-2 py-0.5 text-[12px] font-semibold text-brand">v{{ item.version }}</span>
            <span v-if="item.expert_type === 2" class="rounded-full bg-amber-50 px-2 py-0.5 text-[12px] font-semibold text-amber-700">专家团</span>
            <span v-if="item.domain" class="rounded-full bg-cyan-50 px-2 py-0.5 text-[12px] font-medium text-cyan-700">{{ item.domain }}</span>
          </div>
          <div class="mt-1.5 text-[13px] text-ink-3">
            👤 <router-link v-if="item.developer_id" :to="`/dev/${item.developer_id}`" class="text-brand hover:underline">{{ item.developer_name || '匿名开发者' }}</router-link>
            <span v-else>{{ item.developer_name || '匿名开发者' }}</span>
            · ⬇ {{ item.usage_count }} 次安装 · 更新于 {{ fmtDate(item.updated_at) }}
          </div>
        </div>
        <div class="flex shrink-0 gap-2 max-sm:w-full">
          <button
            class="rounded-xl bg-brand px-5 py-2.5 text-sm font-semibold text-white shadow-md shadow-brand/25 transition hover:bg-brand-dark max-sm:flex-1"
            @click="installOpen = true"
          >⬇ 安装</button>
          <button
            class="rounded-xl border border-line bg-white px-4 py-2.5 text-sm font-medium text-ink-2 transition hover:border-brand hover:text-brand max-sm:flex-1"
            @click="share"
          >🔗 分享</button>
        </div>
      </div>
      <div v-if="item.tags?.length" class="mt-4 flex flex-wrap gap-1.5">
        <span v-for="t in item.tags" :key="t" class="rounded-full bg-bg-soft px-2.5 py-1 text-[12.5px] text-ink-3">{{ t }}</span>
      </div>
    </div>

    <!-- 简介 -->
    <section class="rounded-2xl border border-line bg-white p-6">
      <h2 class="mb-2.5 text-sm font-semibold text-ink-2">简介</h2>
      <p class="whitespace-pre-wrap text-[14px] leading-relaxed text-ink-2">{{ item.description || '暂无描述' }}</p>
    </section>

    <!-- 示例提示词 -->
    <section v-if="item.sample_prompts?.length" class="rounded-2xl border border-line bg-white p-6">
      <h2 class="mb-3 text-sm font-semibold text-ink-2">示例提示词</h2>
      <div class="flex flex-col gap-2">
        <button
          v-for="(p, i) in item.sample_prompts"
          :key="i"
          class="group flex items-center gap-2 rounded-xl border border-line px-4 py-2.5 text-left text-[14px] text-ink-2 transition hover:border-brand hover:text-brand"
          @click="copy(p)"
        >
          💬 {{ p }}
          <span class="ml-auto shrink-0 text-[12.5px] text-ink-3 opacity-0 transition group-hover:opacity-100">点击复制</span>
        </button>
      </div>
    </section>

    <!-- 连接器配置 -->
    <section v-if="item.config && Object.keys(item.config).length" class="rounded-2xl border border-line bg-white p-6">
      <h2 class="mb-2.5 text-sm font-semibold text-ink-2">连接器配置</h2>
      <pre class="overflow-x-auto rounded-xl bg-bg-soft p-4 font-mono text-[13px] leading-relaxed text-ink-2">{{ JSON.stringify(item.config, null, 2) }}</pre>
    </section>

    <!-- 价格 -->
    <section class="rounded-2xl border border-line bg-white p-6">
      <h2 class="mb-2 text-sm font-semibold text-ink-2">价格</h2>
      <p class="text-lg font-bold" :class="item.price ? 'text-amber-600' : 'text-emerald-600'">
        {{ item.price ? `¥${item.price}` : '免费' }}
      </p>
    </section>

    <!-- 安装对话框 -->
    <div v-if="installOpen" class="fixed inset-0 z-50 flex items-center justify-center bg-ink/45 p-4" @click.self="installOpen = false">
      <div class="flex w-full max-w-lg flex-col gap-3 rounded-2xl bg-white p-6 shadow-2xl">
        <h3 class="text-base font-bold">安装「{{ item.name }}」</h3>
        <template v-if="item.has_package">
          <p class="text-[13px] text-ink-3">方式一：在 BioAgent OS 会话中直接说（推荐，自动识别专家/技能包）：</p>
          <div class="select-all rounded-xl bg-bg-soft p-3 font-mono text-[13px] leading-relaxed">安装技能 {{ item.install_url }}</div>
          <p class="text-[13px] text-ink-3">方式二：在 BioAgent OS「技能 / 专家」页的安装输入框粘贴安装链接：</p>
          <div class="select-all rounded-xl bg-bg-soft p-3 font-mono text-[13px] leading-relaxed">{{ item.install_url }}</div>
          <p class="text-[13px] text-ink-3">方式三：直接下载安装包：</p>
          <a
            class="inline-flex w-fit items-center rounded-xl border border-line px-4 py-2 text-sm font-medium text-ink-2 transition hover:border-brand hover:text-brand"
            :href="item.install_url"
            download
          >⬇ 下载 {{ item.slug }}.zip</a>
        </template>
        <template v-else>
          <p class="text-[13px] text-ink-3">该条目尚未上传安装包，可联系开发者「{{ item.developer_name }}」补充。</p>
        </template>
        <div class="mt-2 flex justify-end gap-2">
          <button class="rounded-lg border border-line px-3.5 py-1.5 text-[13px] font-medium text-ink-2 transition hover:border-brand hover:text-brand" @click="copy(item.install_url)">复制安装链接</button>
          <button class="rounded-lg border border-line px-3.5 py-1.5 text-[13px] font-medium text-ink-2 transition hover:border-brand hover:text-brand" @click="installOpen = false">关闭</button>
        </div>
      </div>
    </div>
  </div>
  <div v-else-if="failed" class="py-20 text-center">
    <div class="text-4xl">😕</div>
    <div class="mt-3 text-[15px] font-semibold text-ink-2">条目不存在或已停用</div>
    <router-link to="/" class="mt-2 inline-block text-[13px] text-brand hover:underline">‹ 返回市场</router-link>
  </div>
  <div v-else class="py-20 text-center text-sm text-ink-3">加载中…</div>
</template>

<script setup>
import { computed, inject, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getItem } from '../api'

const route = useRoute()
const item = ref(null)
const failed = ref(false)
const installOpen = ref(false)
const toast = inject('toast')

const kind = computed(() => route.params.kind)
const kindIcon = computed(() => ({ experts: '🧬', skills: '⚡', connectors: '🔌' }[kind.value]))

function fmtDate(t) {
  if (!t) return '—'
  const d = new Date(t)
  return Number.isNaN(d.getTime()) ? '—' : d.toLocaleDateString('zh-CN')
}

async function copy(text) {
  try {
    await navigator.clipboard.writeText(text)
    toast('已复制到剪贴板')
  } catch {
    toast('复制失败，请手动复制')
  }
}

async function share() {
  await copy(location.href)
  toast('分享链接已复制')
}

onMounted(async () => {
  try {
    item.value = await getItem(route.params.kind, route.params.slug)
  } catch {
    item.value = null
    failed.value = true
  }
})
</script>
