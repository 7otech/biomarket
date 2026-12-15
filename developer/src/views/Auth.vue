<template>
  <div class="flex min-h-screen bg-white">
    <!-- 左侧品牌面板（移动端隐藏） -->
    <aside class="panel hidden w-[42%] max-w-[560px] flex-col justify-between p-10 lg:flex xl:p-14">
      <div class="flex items-center gap-3">
        <span class="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand to-brand-light text-base font-extrabold text-white shadow-lg shadow-brand/30">B</span>
        <div class="leading-tight">
          <div class="text-[15px] font-bold text-white">BioAgent 应用市场</div>
          <div class="mt-0.5 text-[12.5px] text-white/45">开发者中心</div>
        </div>
      </div>

      <div>
        <div class="text-[12.5px] font-semibold uppercase tracking-[0.3em] text-white/35">Developer Console</div>
        <h1 class="mt-5 text-[34px] font-bold leading-[1.25] tracking-tight text-white xl:text-[40px]">
          让每一份 AI 能力，<br />都被看见与安装。
        </h1>
        <p class="mt-5 max-w-sm text-[14px] leading-relaxed text-white/55">
          发布专家、技能与连接器，上传安装包后即可被全平台用户一键安装。
        </p>
        <ul class="mt-8 flex flex-col gap-2.5 text-[14px] text-white/70">
          <li class="border-l-2 border-brand-light/70 pl-3">专家 / 技能 / 连接器 · 三类能力自由上架</li>
          <li class="border-l-2 border-brand-light/70 pl-3">安装链接直达 BioAgent OS 会话</li>
          <li class="border-l-2 border-brand-light/70 pl-3">版本管理与安装量追踪</li>
        </ul>
      </div>

      <div class="text-[12.5px] text-white/35">BioAgent 应用市场 · 开发者中心</div>
    </aside>

    <!-- 右侧表单 -->
    <main class="flex flex-1 items-center justify-center px-5 py-10">
      <div class="w-full max-w-[400px]">
        <div class="mb-8">
          <div class="text-[12px] font-bold text-brand">开发者中心</div>
          <h2 class="mt-2 text-[26px] font-bold tracking-tight">{{ mode === 'login' ? '欢迎回来' : '注册开发者账号' }}</h2>
          <p class="mt-2 text-[14px] text-ink-3">
            {{ mode === 'login' ? '登录后上传 / 管理你的专家、技能与连接器' : '注册即可发布作品到应用市场' }}
          </p>
        </div>

        <div class="flex flex-col gap-4">
          <label class="fld">
            <span>登录名</span>
            <input v-model="form.username" class="ipt" placeholder="唯一登录名，≥3 字符" @keydown.enter="submit" />
          </label>
          <label class="fld">
            <span>密码</span>
            <input v-model="form.password" type="password" class="ipt" placeholder="≥6 位" @keydown.enter="submit" />
          </label>
          <template v-if="mode === 'register'">
            <label class="fld">
              <span>昵称（可选）</span>
              <input v-model="form.nickname" class="ipt" placeholder="对外展示名称" />
            </label>
            <label class="fld">
              <span>邮箱（可选）</span>
              <input v-model="form.email" class="ipt" placeholder="找回密码用" />
            </label>
          </template>
          <div v-if="error" class="rounded-lg bg-red-50 px-3 py-2 text-[13px] text-red-600">{{ error }}</div>
          <button
            class="mt-1 rounded-xl bg-brand py-3 text-sm font-semibold text-white shadow-md shadow-brand/25 transition hover:bg-brand-dark disabled:opacity-50"
            :disabled="loading"
            @click="submit"
          >{{ loading ? '请稍候…' : mode === 'login' ? '登 录' : '注册并登录' }}</button>
          <div class="text-center text-[13px] text-ink-3">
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
      </div>
    </main>

    <!-- 忘记密码：邮箱验证码重置 -->
    <div v-if="forgotOpen" class="fixed inset-0 z-50 flex items-center justify-center bg-ink/45 p-4" @click.self="forgotOpen = false">
      <div class="flex w-full max-w-[400px] flex-col gap-3 rounded-2xl bg-white p-6 shadow-2xl">
        <h3 class="text-base font-bold">重置密码</h3>
        <template v-if="!codeSent">
          <p class="text-[13px] text-ink-3">输入注册邮箱，我们发送 6 位验证码（10 分钟有效）</p>
          <input v-model="forgot.email" class="ipt" placeholder="注册邮箱" />
          <button class="rounded-xl bg-brand py-2 text-sm font-semibold text-white transition hover:bg-brand-dark disabled:opacity-50" :disabled="sending || !forgot.email" @click="sendCode">
            {{ sending ? '发送中…' : '发送验证码' }}
          </button>
        </template>
        <template v-else>
          <p class="text-[13px] text-ink-3">验证码已发送（若邮箱已注册），请查收并填写：</p>
          <input v-model="forgot.code" class="ipt" placeholder="6 位验证码" />
          <input v-model="forgot.newPassword" type="password" class="ipt" placeholder="新密码（≥6 位）" />
          <button class="rounded-xl bg-brand py-2 text-sm font-semibold text-white transition hover:bg-brand-dark disabled:opacity-50" :disabled="sending" @click="doReset">
            {{ sending ? '提交中…' : '重置密码' }}
          </button>
        </template>
        <button class="text-[13px] text-ink-3 hover:text-brand" @click="forgotOpen = false">取消</button>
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
.panel {
  background:
    radial-gradient(700px 380px at 90% -5%, rgba(124, 92, 252, 0.32), transparent 60%),
    radial-gradient(560px 340px at -10% 105%, rgba(14, 148, 181, 0.18), transparent 60%),
    linear-gradient(160deg, var(--color-navy) 0%, var(--color-navy-2) 100%);
}
.ipt {
  @apply w-full rounded-xl border border-line bg-white px-3.5 py-2.5 text-sm outline-none transition focus:border-brand;
}
.fld {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.fld > span {
  font-size: 12.5px;
  font-weight: 550;
  color: var(--color-ink-2);
}
</style>
