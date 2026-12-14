<template>
  <div>
    <div class="tabs">
      <span
        v-for="t in tabs"
        :key="t.key"
        class="tab"
        :class="{ on: kind === t.key }"
        @click="kind = t.key"
      >{{ t.label }}（{{ items[t.key]?.length ?? 0 }}）</span>
      <button class="btn primary sm" style="margin-left:auto" @click="openEdit(null)">＋ 发布{{ tabs.find(t => t.key === kind)?.label }}</button>
    </div>

    <div v-if="!(items[kind] || []).length" class="empty">
      <div class="t">还没有{{ tabs.find(t => t.key === kind)?.label }}</div>
      <div class="muted">点击右上角「发布」创建第一个作品，发布后出现在市场门户</div>
    </div>
    <div v-else class="list">
      <div v-for="it in items[kind]" :key="it.id" class="card row">
        <div class="row-main">
          <div class="row-hd">
            <b>{{ it.name }}</b>
            <span class="tag purple">v{{ it.version }}</span>
            <span v-if="it.expert_type === 2" class="tag amber">专家团</span>
            <span class="tag" :class="it.status === 1 ? 'green' : 'red'">{{ it.status === 1 ? '正常' : '已停用' }}</span>
            <span v-if="it.has_package" class="tag cyan">已传包</span>
          </div>
          <div class="muted desc">{{ it.description || '暂无描述' }}</div>
          <div class="muted">slug: <span class="mono">{{ it.slug }}</span> · ⬇ {{ it.usage_count }} · {{ it.price ? `¥${it.price}` : '免费' }}</div>
        </div>
        <div class="row-ops">
          <label class="btn sm">
            {{ uploading === it.id ? '上传中…' : '上传安装包' }}
            <input type="file" accept=".zip" style="display:none" :disabled="uploading === it.id" @change="(e) => doUpload(it, e)" />
          </label>
          <button class="btn sm" @click="openEdit(it)">编辑</button>
          <button class="btn sm" @click="copyInstall(it)">安装链接</button>
          <button class="btn sm danger" @click="remove(it)">删除</button>
        </div>
      </div>
    </div>

    <!-- 编辑/发布对话框 -->
    <div v-if="editing" class="mask" @click.self="editing = null">
      <div class="dialog">
        <h3>{{ editing.id ? '编辑' : '发布' }}{{ tabs.find(t => t.key === kind)?.label }}</h3>
        <input v-model="form.name" placeholder="名称（必填）" />
        <textarea v-model="form.description" rows="3" placeholder="描述（能力、适用场景）"></textarea>
        <div class="frow">
          <input v-model="tagsText" placeholder="标签（逗号分隔）" />
          <input v-model="form.domain" placeholder="领域（如 biomedical）" style="max-width:160px" />
        </div>
        <div class="frow">
          <input v-model="form.version" placeholder="版本" style="max-width:110px" />
          <input v-model.number="form.price" type="number" min="0" step="0.01" placeholder="价格（0=免费）" style="max-width:140px" />
          <select v-if="kind === 'experts'" v-model.number="form.expert_type">
            <option :value="1">类型：专家</option>
            <option :value="2">类型：专家团</option>
          </select>
        </div>
        <textarea
          v-model="promptsText"
          rows="3"
          placeholder="示例提示词（每行一个）"
        ></textarea>
        <textarea
          v-if="kind === 'connectors'"
          v-model="configText"
          rows="3"
          class="mono"
          placeholder='连接器配置 JSON（如 {"url": "http://...", "headers": {}}）'
        ></textarea>
        <div class="dlg-ft">
          <button class="btn sm" @click="editing = null">取消</button>
          <button class="btn primary sm" :disabled="saving || !form.name.trim()" @click="save">
            {{ saving ? '保存中…' : '保存' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, onMounted, ref } from 'vue'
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
.tabs { display: flex; align-items: center; gap: 4px; border-bottom: 1px solid var(--line); margin-bottom: 16px; }
.tab { padding: 9px 14px; font-size: 13.5px; color: var(--t3); cursor: pointer; border-bottom: 2px solid transparent; }
.tab.on { color: var(--t1); border-bottom-color: var(--purple); font-weight: 580; }
.list { display: flex; flex-direction: column; gap: 10px; }
.row { display: flex; align-items: center; gap: 12px; }
.row-main { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 4px; }
.row-hd { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.desc { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.row-ops { display: flex; gap: 6px; flex-shrink: 0; flex-wrap: wrap; }
.mask { position: fixed; inset: 0; background: rgba(20,22,30,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; }
.dialog {
  background: var(--bg1);
  border-radius: 14px;
  padding: 22px;
  width: 560px;
  max-width: calc(100vw - 40px);
  max-height: 86vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.dialog h3 { font-size: 16px; }
.frow { display: flex; gap: 8px; }
.dlg-ft { display: flex; justify-content: flex-end; gap: 8px; margin-top: 4px; }
</style>
