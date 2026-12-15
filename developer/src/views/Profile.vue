<template>
  <div class="pt-2">
    <div class="mb-5 mt-2">
      <div class="text-[12.5px] font-semibold uppercase tracking-[0.3em] text-ink-3">Profile</div>
      <h2 class="mt-2 text-xl font-bold tracking-tight">我的资料</h2>
      <p class="mt-1 text-[13px] text-ink-3">对外展示信息（门户开发者公开页）与账号安全</p>
    </div>
    <div class="max-w-xl rounded-2xl border border-line bg-white p-6">
      <div class="mb-5 flex items-center gap-3">
        <span class="flex h-12 w-12 items-center justify-center rounded-full bg-violet-50 text-xl">👤</span>
        <div class="min-w-0 flex-1">
          <div class="font-semibold">{{ form.username }}</div>
          <div class="text-[13px] text-ink-3">注册于 {{ fmt(me?.registered_at) }} · 最后登录 {{ fmt(me?.last_login_at) }}</div>
        </div>
        <a
          v-if="me?.id"
          :href="`${portalUrl}/dev/${me.id}`"
          target="_blank"
          class="shrink-0 whitespace-nowrap rounded-lg border border-line px-3 py-1.5 text-[13px] font-medium text-ink-2 transition hover:border-brand hover:text-brand"
        >公开主页 ↗</a>
      </div>
      <div class="flex flex-col gap-3">
        <label class="fld"><span>昵称（对外展示）</span><input v-model="form.nickname" class="ipt" /></label>
        <label class="fld"><span>姓名</span><input v-model="form.real_name" class="ipt" /></label>
        <label class="fld"><span>邮箱（找回密码用）</span><input v-model="form.email" class="ipt" /></label>
        <label class="fld"><span>官网</span><input v-model="form.website" class="ipt" placeholder="https://…" /></label>
        <label class="fld"><span>手机号</span><input v-model="form.phone" class="ipt" /></label>
        <label class="fld"><span>简介</span><textarea v-model="form.bio" rows="3" class="ipt"></textarea></label>
        <label class="fld"><span>修改密码（留空不变）</span><input v-model="form.password" type="password" class="ipt" placeholder="新密码（≥6 位）" /></label>
      </div>
      <div class="mt-5 flex justify-end">
        <button class="rounded-xl bg-brand px-5 py-2 text-sm font-semibold text-white transition hover:bg-brand-dark disabled:opacity-50" :disabled="saving" @click="save">
          {{ saving ? '保存中…' : '保存' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, onMounted, ref } from 'vue'
import { getMe, updateMe } from '../api'

const toast = inject('toast')
const me = inject('me')
const saving = ref(false)
const form = ref({})

// 门户公开地址：7otech.com 域走门户子域，否则同主机 :5194（VITE_PORTAL_URL 可覆盖）
const portalUrl = import.meta.env.VITE_PORTAL_URL
  || (location.hostname.endsWith('7otech.com')
    ? 'https://biomarket.7otech.com'
    : `${location.protocol}//${location.hostname}:5194`)

function fmt(t) {
  const d = t ? new Date(t) : null
  return d && !Number.isNaN(d.getTime()) ? d.toLocaleString('zh-CN') : '—'
}

async function load() {
  try {
    const m = await getMe()
    form.value = { ...m, password: '' }
  } catch { /* 401 拦截 */ }
}

async function save() {
  if (saving.value) return
  if (form.value.password && form.value.password.length < 6) {
    toast('新密码至少 6 位')
    return
  }
  saving.value = true
  try {
    const payload = { ...form.value }
    if (!payload.password) delete payload.password
    const m = await updateMe(payload)
    if (me) me.value = m
    form.value.password = ''
    toast('已保存')
  } catch (e) {
    toast(e?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>

<style scoped>
@reference "../styles.css";
.ipt {
  @apply w-full rounded-xl border border-line bg-white px-3.5 py-2.5 text-sm outline-none transition focus:border-brand;
}
.fld {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.fld > span {
  font-size: 12px;
  color: var(--color-ink-3);
}
</style>
