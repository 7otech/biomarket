<template>
  <div>
    <header class="hd">
      <div class="hd-in">
        <span class="logo">⚙ 市场管理后台</span>
        <span style="flex:1"></span>
        <button v-if="authed" class="btn sm" @click="logout">退出</button>
      </div>
    </header>
    <main class="main">
      <router-view />
    </main>
    <div v-if="toast" class="toast">{{ toast }}</div>
  </div>
</template>

<script setup>
import { computed, provide, ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const authed = computed(() => !!localStorage.getItem('biomarket_admin_token'))
const toast = ref('')
let timer = null
function showToast(msg) {
  toast.value = msg
  clearTimeout(timer)
  timer = setTimeout(() => (toast.value = ''), 2200)
}
provide('toast', showToast)

function logout() {
  localStorage.removeItem('biomarket_admin_token')
  router.push('/login')
}
</script>

<style scoped>
.hd { background: var(--bg1); border-bottom: 1px solid var(--line); }
.hd-in { max-width: 1200px; margin: 0 auto; padding: 13px 20px; display: flex; align-items: center; }
.logo { font-size: 16px; font-weight: 640; }
.main { max-width: 1200px; margin: 0 auto; padding: 22px 20px 60px; }
</style>
