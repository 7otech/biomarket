<template>
  <div class="flex justify-center px-4 pt-10 sm:pt-16">
    <div class="flex w-full max-w-[400px] flex-col gap-4 rounded-2xl border border-line bg-white p-6 shadow-sm sm:p-7">
      <div class="text-center">
        <div class="text-3xl">🛠</div>
        <h1 class="mt-2 text-lg font-bold">{{ mode === 'login' ? '开发者登录' : '注册开发者账号' }}</h1>
        <p class="mt-1 text-xs text-ink-3">
          {{ mode === 'login' ? '登录后上传/管理你的专家、技能与连接器' : '注册即可发布专家、技能与连接器到应用市场' }}
        </p>
      </div>
      <input v-model="form.username" class="ipt" placeholder="登录名（唯一，≥3 字符）" @keydown.enter="submit" />
      <input v-model="form.password" type="password" class="ipt" placeholder="密码（≥6 位）" @keydown.enter="submit" />
      <template v-if="mode === 'register'">
        <input v-model="form.nickname" class="ipt" placeholder="昵称（对外展示，可选）" />
        <input v-model="form.email" class="ipt" placeholder="邮箱（可选）" />
      </template>
      <div v-if="error" class="rounded-lg bg-red-50 px-3 py-2 text-xs text-red-600">{{ error }}</div>
      <button
        class="rounded-xl bg-brand py-2.5 text-sm font-semibold text-white shadow-md shadow-brand/25 transition hover:bg-brand-dark disabled:opacity-50"
        :disabled="loading"
        @click="submit"
      >{{ loading ? '请稍候…' : mode === 'login' ? '登 录' : '注册并登录' }}</button>
      <div class="text-center text-xs text-ink-3">
        {{ mode === 'login' ? '还没有账号？' : '已有账号？' }}
        <a class="cursor-pointer font-medium text-brand hover:underline" @click="switchMode">
          {{ mode === 'login' ? '立即注册' : '去登录' }}
        </a>
        <template v-if="mode === 'login'">
          <span class="mx-1">·</span>
          <a class="cursor-pointer text-ink-3 hover:text-brand hover:underline" @click="forgotOpen = true">忘记密码？</a>
        </template>
      </div>
    </div>

    <!-- 忘记密码：邮箱验证码重置 -->
    <div v-if="forgotOpen" class="fixed inset-0 z-50 flex items-center justify-center bg-ink/45 p-4" @click.self="forgotOpen = false">
      <div class="flex w-full max-w-[400px] flex-col gap-3 rounded-2xl bg-white p-6 shadow-2xl">
        <h3 class="text-base font-bold">重置密码</h3>
        <template v-if="!codeSent">
          <p class="text-xs text-ink-3">输入注册邮箱，我们发送 6 位验证码（10 分钟有效）</p>
          <input v-model="forgot.email" class="ipt" placeholder="注册邮箱" />
          <button class="rounded-xl bg-brand py-2 text-sm font-semibold text-white transition hover:bg-brand-dark disabled:opacity-50" :disabled="sending || !forgot.email" @click="sendCode">
            {{ sending ? '发送中…' : '发送验证码' }}
          </button>
        </template>
        <template v-else>
          <p class="text-xs text-ink-3">验证码已发送（若邮箱已注册），请查收并填写：</p>
          <input v-model="forgot.code" class="ipt" placeholder="6 位验证码" />
          <input v-model="forgot.newPassword" type="password" class="ipt" placeholder="新密码（≥6 位）" />
          <button class="rounded-xl bg-brand py-2 text-sm font-semibold text-white transition hover:bg-brand-dark disabled:opacity-50" :disabled="sending" @click="doReset">
            {{ sending ? '提交中…' : '重置密码' }}
          </button>
        </template>
        <button class="text-xs text-ink-3 hover:text-brand" @click="forgotOpen = false">取消</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, ref } from 'vue'
import { useRouter } from 'vue-router'
import { login, register, forgotPassword, resetPassword } from '../api'

const emit = defineEmits(['logged-in'])
const router = useRouter()
const toast = inject('toast')
const mode = ref('login')
const loading = ref(false)
const error = ref('')
const form = ref({ username: '', password: '', nickname: '', email: '' })

/* 忘记密码 */
const forgotOpen = ref(false)
const codeSent = ref(false)
const sending = ref(false)
const forgot = ref({ email: '', code: '', newPassword: '' })

async function sendCode() {
  if (sending.value) return
  sending.value = true
  try {
    await forgotPassword(forgot.value.email)
    codeSent.value = true
    toast('验证码已发送（10 分钟有效）')
  } catch (e) {
    toast(e?.response?.data?.detail || '发送失败')
  } finally {
    sending.value = false
  }
}

async function doReset() {
  if (sending.value) return
  sending.value = true
  try {
    await resetPassword(forgot.value)
    toast('密码已重置，请用新密码登录')
    forgotOpen.value = false
    codeSent.value = false
    forgot.value = { email: '', code: '', newPassword: '' }
  } catch (e) {
    toast(e?.response?.data?.detail || '重置失败（验证码无效或过期）')
  } finally {
    sending.value = false
  }
}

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
@reference "../styles.css";
.ipt {
  @apply w-full rounded-xl border border-line bg-white px-3.5 py-2.5 text-sm outline-none transition focus:border-brand;
}
</style>
