<template>
  <!-- 登录/注册页：分屏布局，不套顶栏 -->
  <router-view v-if="isAuth" @logged-in="loadMe" />

  <div v-else class="flex min-h-screen flex-col">
    <header class="border-b border-line bg-white">
      <div class="mx-auto flex max-w-5xl items-center gap-3 px-5 py-3.5">
        <router-link to="/" class="flex items-center gap-2.5 whitespace-nowrap hover:no-underline">
          <span class="flex h-7 w-7 items-center justify-center rounded-lg bg-gradient-to-br from-brand to-brand-light text-[14px] font-extrabold text-white shadow-sm shadow-brand/40">B</span>
          <span class="text-[16px] font-bold tracking-tight">开发者中心</span>
        </router-link>
        <span class="hidden text-[13px] text-ink-3 md:inline">BioAgent 应用市场</span>
        <span class="flex-1"></span>
        <template v-if="hasToken">
          <router-link to="/" class="nav-lk">我的作品</router-link>
          <router-link to="/profile" class="nav-lk">我的资料</router-link>
          <span v-if="me" class="hidden whitespace-nowrap text-[13px] text-ink-3 sm:inline">👤 {{ me.nickname || me.username }}</span>
          <button class="whitespace-nowrap rounded-lg border border-line px-3 py-1.5 text-[13px] text-ink-2 transition hover:border-brand hover:text-brand" @click="logout">退出登录</button>
        </template>
      </div>
    </header>
    <main class="mx-auto w-full max-w-5xl flex-1 px-5 pb-20">
      <router-view @logged-in="loadMe" />
    </main>
    <footer class="border-t border-line bg-white">
      <div class="mx-auto flex max-w-5xl flex-wrap items-center gap-2 px-5 py-4 text-[12.5px] text-ink-3">
        <span class="font-semibold text-ink-2">BioAgent 应用市场 · 开发者中心</span>
        <span class="flex-1"></span>
        <span>专家 · 技能 · 连接器能力市场</span>
      </div>
    </footer>
    <transition name="fade">
      <div v-if="toast" class="fixed left-1/2 top-5 z-50 -translate-x-1/2 rounded-xl bg-ink px-5 py-2.5 text-sm text-white shadow-xl">
        {{ toast }}
      </div>
    </transition>
  </div>
</template>

<script setup>
import { computed, onMounted, provide, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getMe } from './api'

const route = useRoute()
const router = useRouter()
const me = ref(null)
const toast = ref('')
let timer = null
function showToast(msg) {
  toast.value = msg
  clearTimeout(timer)
  timer = setTimeout(() => (toast.value = ''), 2200)
}
provide('toast', showToast)
provide('me', me)

const isAuth = computed(() => route.name === 'auth')
// 退出登录不依赖 me 加载成功（me 接口异常时也要能退出）；me 变化驱动重算
const hasToken = computed(() => !!me.value || !!localStorage.getItem('biomarket_dev_token'))

async function loadMe() {
  try {
    me.value = await getMe()
  } catch {
    me.value = null
  }
}
function logout() {
  localStorage.removeItem('biomarket_dev_token')
  me.value = null
  router.push('/auth')
}
onMounted(loadMe)
</script>

<style>
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
.nav-lk {
  font-size: 13px;
  color: var(--color-ink-2);
  text-decoration: none;
  white-space: nowrap;
}
.nav-lk:hover, .nav-lk.router-link-active {
  color: var(--color-brand);
}
</style>
