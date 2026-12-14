<template>
  <div class="auth">
    <div class="card box">
      <h1>管理后台登录</h1>
      <p class="muted">BioAgent 应用市场运营管理</p>
      <input v-model="username" placeholder="管理员账号" @keydown.enter="submit" />
      <input v-model="password" type="password" placeholder="密码" @keydown.enter="submit" />
      <div v-if="error" class="err">{{ error }}</div>
      <button class="btn primary" style="justify-content:center" :disabled="loading" @click="submit">
        {{ loading ? '请稍候…' : '登 录' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { adminLogin } from '../api'

const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  if (loading.value) return
  error.value = ''
  loading.value = true
  try {
    const r = await adminLogin(username.value, password.value)
    localStorage.setItem('biomarket_admin_token', r.token)
    router.push('/')
  } catch (e) {
    error.value = e?.response?.data?.detail || '登录失败'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth { display: flex; justify-content: center; padding-top: 60px; }
.box { width: 360px; display: flex; flex-direction: column; gap: 12px; padding: 28px; }
.box h1 { font-size: 19px; font-weight: 640; }
.err { color: var(--red); font-size: 12.5px; }
</style>
