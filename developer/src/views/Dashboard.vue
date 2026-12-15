<template>
  <div>
    <!-- 品牌带页头 -->
    <div class="brand-band">
      <div class="mx-auto flex max-w-5xl flex-wrap items-end gap-4 px-5 py-9 sm:py-11">
        <div class="min-w-0 flex-1 basis-64">
          <div class="text-[12.5px] font-semibold uppercase tracking-[0.3em] text-white/40">Developer Console</div>
          <h1 class="mt-3 text-2xl font-bold tracking-tight text-white sm:text-3xl">我的作品</h1>
          <p class="mt-2 text-[14px] text-white/55">共 {{ totalItems }} 个作品 · 累计 {{ totalUsage }} 次安装</p>
        </div>
        <button
          class="shrink-0 whitespace-nowrap rounded-xl bg-brand px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-brand/30 transition hover:bg-brand-dark"
          @click="openEdit(null)"
        >＋ 发布{{ tabs.find(t => t.key === kind)?.label }}</button>
      </div>
    </div>

    <!-- Tabs -->
    <div class="no-scrollbar mb-5 mt-6 flex items-center gap-1 overflow-x-auto border-b border-line">
      <button
        v-for="t in tabs"
        :key="t.key"
        class="-mb-px shrink-0 whitespace-nowrap border-b-2 px-4 py-2.5 text-[14px] font-medium transition"
        :class="kind === t.key ? 'border-brand text-ink' : 'border-transparent text-ink-3 hover:text-ink-2'"
        @click="kind = t.key"
      >{{ t.label }}（{{ items[t.key]?.length ?? 0 }}）</button>
    </div>

    <div v-if="!(items[kind] || []).length" class="py-20 text-center">
      <div class="text-4xl">📦</div>
      <div class="mt-3 text-[15px] font-semibold text-ink-2">还没有{{ tabs.find(t => t.key === kind)?.label }}</div>
      <div class="mt-1 text-[13px] text-ink-3">点击右上角「发布」创建第一个作品，发布后出现在市场门户</div>
    </div>

    <div v-else class="flex flex-col gap-3">
      <div
        v-for="it in items[kind]"
        :key="it.id"
        class="flex flex-col gap-3 rounded-2xl border border-line bg-white p-4 transition hover:-translate-y-0.5 hover:border-brand/50 hover:shadow-lg hover:shadow-brand/5 sm:flex-row sm:items-center sm:gap-4"
      >
        <div class="min-w-0 flex-1">
          <div class="flex flex-wrap items-center gap-2">
            <b class="text-[14.5px]">{{ it.name }}</b>
            <span class="rounded-full bg-violet-50 px-2 py-0.5 text-[12px] font-semibold text-brand">v{{ it.version }}</span>
            <span v-if="it.expert_type === 2" class="rounded-full bg-amber-50 px-2 py-0.5 text-[12px] font-semibold text-amber-700">专家团</span>
            <span class="rounded-full px-2 py-0.5 text-[12px] font-semibold" :class="it.status === 1 ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-600'">
              {{ it.status === 1 ? '正常' : '已停用' }}
            </span>
            <span v-if="it.has_package" class="rounded-full bg-cyan-50 px-2 py-0.5 text-[12px] font-medium text-cyan-700">已传包</span>
          </div>
          <div class="mt-1 truncate text-[13px] text-ink-3">{{ it.description || '暂无描述' }}</div>
          <div class="mt-1 text-[12.5px] text-ink-3">
            slug: <span class="font-mono">{{ it.slug }}</span> · ⬇ {{ it.usage_count }} · {{ it.price ? `¥${it.price}` : '免费' }}
          </div>
        </div>
        <div class="flex shrink-0 flex-wrap gap-1.5 sm:justify-end">
          <label class="btn-line">
            {{ uploading === it.id ? '上传中…' : '上传安装包' }}
            <input type="file" accept=".zip" class="hidden" :disabled="uploading === it.id" @change="(e) => doUpload(it, e)" />
          </label>
          <button class="btn-line" @click="openEdit(it)">编辑</button>
          <button class="btn-line" @click="copyInstall(it)">安装链接</button>
          <button class="btn-line text-red-600 hover:border-red-300 hover:text-red-600" @click="remove(it)">删除</button>
        </div>
      </div>
    </div>

    <!-- 编辑/发布对话框 -->
    <div v-if="editing" class="fixed inset-0 z-50 flex items-center justify-center bg-ink/45 p-4" @click.self="editing = null">
      <div class="flex max-h-[86vh] w-full max-w-xl flex-col gap-3 overflow-y-auto rounded-2xl bg-white p-6 shadow-2xl">
        <h3 class="text-base font-bold">{{ editing.id ? '编辑' : '发布' }}{{ tabs.find(t => t.key === kind)?.label }}</h3>
        <input v-model="form.name" class="ipt" placeholder="名称（必填）" />
        <textarea v-model="form.description" rows="3" class="ipt" placeholder="描述（能力、适用场景）"></textarea>
        <div class="flex gap-2">
          <input v-model="tagsText" class="ipt" placeholder="标签（逗号分隔）" />
          <input v-model="form.domain" class="ipt max-w-40" placeholder="领域（如 biomedical）" />
        </div>
        <div class="flex gap-2">
          <input v-model="form.version" class="ipt max-w-28" placeholder="版本" />
          <input v-model.number="form.price" type="number" min="0" step="0.01" class="ipt max-w-36" placeholder="价格（0=免费）" />
          <select v-if="kind === 'experts'" v-model.number="form.expert_type" class="ipt">
            <option :value="1">类型：专家</option>
            <option :value="2">类型：专家团</option>
          </select>
        </div>
        <textarea v-model="promptsText" rows="3" class="ipt" placeholder="示例提示词（每行一个）"></textarea>
        <textarea
          v-if="kind === 'connectors'"
          v-model="configText"
          rows="3"
          class="ipt font-mono text-[13px]"
          placeholder='连接器配置 JSON（如 {"url": "http://...", "headers": {}}）'
        ></textarea>
        <div class="mt-1 flex justify-end gap-2">
          <button class="btn-line" @click="editing = null">取消</button>
          <button
            class="rounded-lg bg-brand px-4 py-1.5 text-[13px] font-semibold text-white transition hover:bg-brand-dark disabled:opacity-50"
            :disabled="saving || !form.name?.trim()"
            @click="save"
          >{{ saving ? '保存中…' : '保存' }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, inject, onMounted, ref } from 'vue'
import { createItem, deleteItem, myItems, updateItem, uploadPackage } from '../api'

const toast = inject('toast')
const tabs = [
  { key: 'experts', label: '专家' },
  { key: 'skills', label: '技能' },
  { key: 'connectors', label: '连接器' },
]
const kind = ref('experts')
const items = ref({ experts: [], skills: [], connectors: [] })
const editing = ref(null)
const saving = ref(false)
const uploading = ref('')
const form = ref({})
const tagsText = ref('')
const promptsText = ref('')
const configText = ref('')

const totalItems = computed(() => tabs.reduce((n, t) => n + (items.value[t.key]?.length ?? 0), 0))
const totalUsage = computed(() =>
  tabs.reduce((n, t) => n + (items.value[t.key] ?? []).reduce((s, x) => s + (x.usage_count || 0), 0), 0))

async function load() {
  try {
    items.value = await myItems()
  } catch { /* 401 由拦截器处理 */ }
}

function openEdit(it) {
  editing.value = it || {}
  form.value = it
    ? { ...it }
    : { name: '', description: '', tags: [], domain: '', version: '1.0.0', sample_prompts: [], price: 0, expert_type: 1, config: null }
  tagsText.value = (form.value.tags || []).join(', ')
  promptsText.value = (form.value.sample_prompts || []).join('\n')
  configText.value = form.value.config ? JSON.stringify(form.value.config, null, 2) : ''
}

async function save() {
  if (saving.value) return
  saving.value = true
  const payload = {
    name: form.value.name,
    description: form.value.description || '',
    tags: tagsText.value.split(',').map((s) => s.trim()).filter(Boolean),
    domain: (form.value.domain || '').trim(),
    version: form.value.version || '1.0.0',
    sample_prompts: promptsText.value.split('\n').map((s) => s.trim()).filter(Boolean),
    price: Number(form.value.price) || 0,
    expert_type: form.value.expert_type,
    config: undefined,
  }
  if (kind.value === 'connectors' && configText.value.trim()) {
    try {
      payload.config = JSON.parse(configText.value)
    } catch {
      toast('配置 JSON 格式错误')
      saving.value = false
      return
    }
  }
  try {
    if (editing.value?.id) await updateItem(kind.value, editing.value.id, payload)
    else await createItem(kind.value, payload)
    toast('已保存')
    editing.value = null
    await load()
  } catch (e) {
    toast(e?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function doUpload(it, e) {
  const file = e.target.files?.[0]
  e.target.value = ''
  if (!file) return
  uploading.value = it.id
  try {
    await uploadPackage(kind.value, it.id, file)
    toast(`安装包已上传（${(file.size / 1024).toFixed(0)}KB）`)
    await load()
  } catch (err) {
    toast(err?.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = ''
  }
}

async function copyInstall(it) {
  try {
    await navigator.clipboard.writeText(it.install_url)
    toast('安装链接已复制')
  } catch {
    toast(it.install_url)
  }
}

async function remove(it) {
  if (!confirm(`删除「${it.name}」？安装包一并删除，不可恢复。`)) return
  try {
    await deleteItem(kind.value, it.id)
    toast('已删除')
    await load()
  } catch (e) {
    toast(e?.response?.data?.detail || '删除失败')
  }
}

onMounted(load)
</script>

<style scoped>
@reference "../styles.css";
.ipt {
  @apply w-full rounded-xl border border-line bg-white px-3.5 py-2.5 text-sm outline-none transition focus:border-brand;
}
.btn-line {
  @apply inline-flex cursor-pointer items-center rounded-lg border border-line bg-white px-3 py-1.5 text-[13px] font-medium text-ink-2 transition hover:border-brand hover:text-brand;
}
</style>
