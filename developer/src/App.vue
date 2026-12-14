<template>
  <div>
    <header class="hd">
      <div class="hd-in">
        <span class="logo">🛠 开发者中心</span>
        <span class="sub">BioAgent 应用市场</span>
        <span style="flex:1"></span>
        <template v-if="me">
          <span class="muted">👤 {{ me.nickname || me.username }}</span>
          <button class="btn sm" @click="logout">退出</button>
        </template>
      </div>
    </header>
    <main class="main">
      <router-view @logged-in="loadMe" />
    </main>
    <div v-if="toast" class="toast">{{ toast }}</div>
  </div>
</template>

<script setup>
import { onMounted, provide, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getMe } from './api'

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

<style scoped>
.hd { background: var(--bg1); border-bottom: 1px solid var(--line); }
.hd-in {
  max-width: 1000px;
  margin: 0 auto;
  padding: 13px 20px;
  display: flex;
  align-items: center;
  gap: 10px;
}
.logo { font-size: 16px; font-weight: 640; }
.sub { color: var(--t4); font-size: 12px; }
.main { max-width: 1000px; margin: 0 auto; padding: 24px 20px 60px; }
</style>
