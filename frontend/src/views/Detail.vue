<template>
  <div v-if="item" class="detail">
    <router-link to="/" class="muted">‹ 返回市场</router-link>
    <div class="card hd-card">
      <div class="hd-row">
        <span class="icon">{{ kindIcon }}</span>
        <div class="hd-main">
          <div class="name-row">
            <h1>{{ item.name }}</h1>
            <span class="tag purple">v{{ item.version }}</span>
            <span v-if="item.expert_type === 2" class="tag amber">专家团</span>
            <span v-if="item.domain" class="tag cyan">{{ item.domain }}</span>
          </div>
          <div class="muted">👤 {{ item.developer_name || '匿名开发者' }} · ⬇ {{ item.usage_count }} 次安装 · 更新于 {{ fmtDate(item.updated_at) }}</div>
        </div>
        <div class="actions">
          <button class="btn primary" @click="installOpen = true">⬇ 安装</button>
          <button class="btn" @click="share">🔗 分享</button>
        </div>
      </div>
      <div class="tags" v-if="item.tags?.length">
        <span v-for="t in item.tags" :key="t" class="tag">{{ t }}</span>
      </div>
    </div>

    <div class="card">
      <h2>简介</h2>
      <p class="desc">{{ item.description || '暂无描述' }}</p>
    </div>

    <div v-if="item.sample_prompts?.length" class="card">
      <h2>示例提示词</h2>
      <div v-for="(p, i) in item.sample_prompts" :key="i" class="prompt" @click="copy(p)">
        💬 {{ p }}<span class="copy muted">点击复制</span>
      </div>
    </div>

    <div v-if="item.config && Object.keys(item.config).length" class="card">
      <h2>连接器配置</h2>
      <pre class="config mono">{{ JSON.stringify(item.config, null, 2) }}</pre>
    </div>

    <div class="card">
      <h2>价格</h2>
      <p class="price-line" :class="{ free: !item.price }">{{ item.price ? `¥${item.price}` : '免费' }}</p>
    </div>

    <!-- 安装对话框 -->
    <div v-if="installOpen" class="mask" @click.self="installOpen = false">
      <div class="dialog">
        <h3>安装「{{ item.name }}」</h3>
        <template v-if="item.has_package">
          <p class="muted">方式一：在 BioAgent OS 会话中直接说（推荐，自动识别专家/技能包）：</p>
          <div class="cmd mono">安装技能 {{ item.install_url }}</div>
          <p class="muted">方式二：在 BioAgent OS「技能 / 专家」页的安装输入框粘贴安装链接：</p>
          <div class="cmd mono">{{ item.install_url }}</div>
          <p class="muted">方式三：直接下载安装包：</p>
          <a class="btn" :href="item.install_url" download>⬇ 下载 {{ item.slug }}.zip</a>
        </template>
        <template v-else>
          <p class="muted">该条目尚未上传安装包，可联系开发者「{{ item.developer_name }}」补充。</p>
        </template>
        <div class="dlg-ft">
          <button class="btn sm" @click="copy(item.install_url)">复制安装链接</button>
          <button class="btn sm" @click="installOpen = false">关闭</button>
        </div>
      </div>
    </div>
  </div>
  <div v-else class="empty"><div class="t">加载中…</div></div>
</template>

<script setup>
import { computed, inject, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getItem } from '../api'

const route = useRoute()
const item = ref(null)
const installOpen = ref(false)
const toast = inject('toast')

const kindIcon = computed(() => ({ experts: '🧬', skills: '⚡', connectors: '🔌' }[route.params.kind]))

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
  }
})
</script>

<style scoped>
.detail { display: flex; flex-direction: column; gap: 14px; }
.hd-card { padding: 22px; }
.hd-row { display: flex; gap: 16px; align-items: flex-start; }
.icon { font-size: 42px; }
.hd-main { flex: 1; min-width: 0; }
.name-row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 6px; }
.name-row h1 { font-size: 22px; font-weight: 640; }
.actions { display: flex; gap: 8px; flex-shrink: 0; }
.tags { display: flex; gap: 6px; margin-top: 12px; flex-wrap: wrap; }
.card h2 { font-size: 14px; font-weight: 600; margin-bottom: 10px; color: var(--t2); }
.desc { color: var(--t2); line-height: 1.7; white-space: pre-wrap; }
.prompt {
  padding: 9px 12px;
  border: 1px solid var(--line);
  border-radius: 8px;
  margin-bottom: 8px;
  cursor: pointer;
  font-size: 13px;
  color: var(--t2);
  display: flex;
  align-items: center;
  gap: 8px;
}
.prompt:hover { border-color: var(--purple); }
.prompt .copy { margin-left: auto; font-size: 11px; }
.config {
  background: var(--bg2);
  border-radius: 8px;
  padding: 12px;
  font-size: 12px;
  overflow-x: auto;
}
.price-line { font-size: 18px; font-weight: 640; color: var(--amber); }
.price-line.free { color: var(--green); }
.mask {
  position: fixed;
  inset: 0;
  background: rgba(20, 22, 30, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}
.dialog {
  background: var(--bg1);
  border-radius: 14px;
  padding: 22px;
  width: 520px;
  max-width: calc(100vw - 40px);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.dialog h3 { font-size: 16px; }
.cmd {
  background: var(--bg2);
  border-radius: 8px;
  padding: 10px 12px;
  font-size: 12px;
  word-break: break-all;
  user-select: all;
}
.dlg-ft { display: flex; justify-content: flex-end; gap: 8px; margin-top: 6px; }
</style>
