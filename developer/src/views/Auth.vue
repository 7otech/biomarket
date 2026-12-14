<template>
  <div class="auth">
    <div class="card box">
      <h1>{{ mode === 'login' ? '开发者登录' : '注册开发者账号' }}</h1>
      <p class="muted">{{ mode === 'login' ? '登录后上传/管理你的专家、技能与连接器' : '注册即可发布专家、技能与连接器到应用市场' }}</p>
      <input v-model="form.username" placeholder="登录名（唯一，≥3 字符）" @keydown.enter="submit" />
      <input v-model="form.password" type="password" placeholder="密码（≥6 位）" @keydown.enter="submit" />
      <template v-if="mode === 'register'">
        <input v-model="form.nickname" placeholder="昵称（对外展示，可选）" />
        <input v-model="form.email" placeholder="邮箱（可选）" />
      </template>
      <div v-if="error" class="err">{{ error }}</div>
      <button class="btn primary" style="justify-content:center" :disabled="loading" @click="submit">
        {{ loading ? '请稍候…' : mode === 'login' ? '登 录' : '注册并登录' }}
      </button>
      <div class="switch muted">
        {{ mode === 'login' ? '还没有账号？' : '已有账号？' }}
        <a @click="switchMode">{{ mode === 'login' ? '立即注册' : '去登录' }}</a>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, ref } from 'vue'
import { useRouter } from 'vue-router'
import { login, register } from '../api'

const emit = defineEmits(['logged-in'])
const router = useRouter()
const toast = inject('toast')
const mode = ref('login')
const loading = ref(false)
const error = ref('')
const form = ref({ username: '', password: '', nickname: '', email: '' })

function switchMode() {
  mode.value = mode.value === 'login' ? 'register' : 'login'
  error.value = ''
}

async function submit() {
  if (loading.value) return
  error.value = ''
  loading.value = true
  try {
    const r = mode.value === 'login'
      ? await login({ username: form.value.username, password: form.value.password })
      : await register(form.value)
    localStorage.setItem('biomarket_dev_token', r.token)
    emit('logged-in')
    toast(`欢迎，${r.developer.nickname || r.developer.username}`)
    router.push('/')
  } catch (e) {
    error.value = e?.response?.data?.detail || '操作失败，请重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth { display: flex; justify-content: center; padding-top: 60px; }
.box {
  width: 380px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 28px;
}
.box h1 { font-size: 19px; font-weight: 640; }
.err { color: var(--red); font-size: 12.5px; }
.switch { text-align: center; }
.switch a { cursor: pointer; }
</style>
