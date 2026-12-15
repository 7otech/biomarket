<template>
  <div>
    <header class="hd">
      <div class="hd-in">
        <router-link to="/" class="logo">🧬 BioAgent 应用市场</router-link>
        <span class="sub">专家 · 技能 · 连接器</span>
        <span style="flex:1"></span>
        <a class="btn sm" :href="devUrl" target="_blank">开发者入驻 →</a>
      </div>
    </header>
    <main class="main">
      <router-view />
    </main>
    <div v-if="toast" class="toast">{{ toast }}</div>
  </div>
</template>

<script setup>
import { provide, ref } from 'vue'

// 开发者控制台地址：7otech.com 域走子域，否则同主机 :5195（VITE_DEV_CONSOLE_URL 可覆盖）
const devUrl = import.meta.env.VITE_DEV_CONSOLE_URL
  || (location.hostname.endsWith('7otech.com')
    ? `${location.protocol}//biomarket-console.7otech.com`
    : `${location.protocol}//${location.hostname}:5195`)
const toast = ref('')
let timer = null
function showToast(msg) {
  toast.value = msg
  clearTimeout(timer)
  timer = setTimeout(() => (toast.value = ''), 2200)
}
provide('toast', showToast)
</script>

<style scoped>
.hd {
  background: var(--bg1);
  border-bottom: 1px solid var(--line);
  position: sticky;
  top: 0;
  z-index: 10;
}
.hd-in {
  max-width: 1100px;
  margin: 0 auto;
  padding: 14px 20px;
  display: flex;
  align-items: center;
  gap: 12px;
}
.logo {
  font-size: 17px;
  font-weight: 640;
  color: var(--t1);
}
.logo:hover { text-decoration: none; }
.sub { color: var(--t4); font-size: 12px; }
.main {
  max-width: 1100px;
  margin: 0 auto;
  padding: 24px 20px 60px;
}
</style>
