<template>
  <div class="pt-2">
    <h2 class="mb-4 text-lg font-bold">我的资料</h2>
    <div class="max-w-xl rounded-2xl border border-line bg-white p-6">
      <div class="mb-5 flex items-center gap-3">
        <span class="flex h-12 w-12 items-center justify-center rounded-full bg-violet-50 text-xl">👤</span>
        <div>
          <div class="font-semibold">{{ form.username }}</div>
          <div class="text-xs text-ink-3">注册于 {{ fmt(me?.registered_at) }} · 最后登录 {{ fmt(me?.last_login_at) }}</div>
        </div>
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
