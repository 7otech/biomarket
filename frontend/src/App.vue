<template>
  <div class="min-h-screen">
    <header class="sticky top-0 z-20 border-b border-line bg-white/80 backdrop-blur-md">
      <div class="mx-auto flex max-w-6xl items-center gap-3 px-5 py-3.5">
        <router-link to="/" class="whitespace-nowrap text-[17px] font-bold tracking-tight hover:no-underline">
          <span class="mr-1">🧬</span>BioAgent <span class="text-brand">应用市场</span>
        </router-link>
        <span class="hidden text-xs text-ink-3 md:inline">专家 · 技能 · 连接器</span>
        <span class="flex-1"></span>
        <a
          class="whitespace-nowrap rounded-lg border border-line bg-white px-3.5 py-1.5 text-xs font-medium text-ink-2 transition hover:border-brand hover:text-brand"
          :href="devUrl"
          target="_blank"
        >开发者入驻 →</a>
      </div>
    </header>
    <main class="mx-auto max-w-6xl px-5 pb-20">
      <router-view />
    </main>
    <transition name="fade">
      <div v-if="toast" class="fixed left-1/2 top-5 z-50 -translate-x-1/2 rounded-xl bg-ink px-5 py-2.5 text-sm text-white shadow-xl">
        {{ toast }}
      </div>
    </transition>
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

<style>
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
