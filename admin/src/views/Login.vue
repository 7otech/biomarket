<template>
  <div class="wrap">
    <div class="box">
      <div class="hd">
        <span class="mark">B</span>
        <h2>BioAgent 应用市场</h2>
        <p>运营管理后台</p>
      </div>
      <el-form @submit.prevent="submit">
        <el-form-item>
          <el-input v-model="username" size="large" placeholder="管理员账号" @keydown.enter="submit" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="password" size="large" type="password" show-password placeholder="密码" @keydown.enter="submit" />
        </el-form-item>
        <el-button class="submit" type="primary" size="large" :loading="loading" @click="submit">
          登 录
        </el-button>
      </el-form>
    </div>
    <p class="foot">专家 · 技能 · 连接器能力市场</p>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { adminLogin } from '../api'

const router = useRouter()
const username = ref('')
const password = ref('')
const loading = ref(false)

async function submit() {
  if (loading.value || !username.value || !password.value) return
  loading.value = true
  try {
    const r = await adminLogin(username.value, password.value)
    localStorage.setItem('biomarket_admin_token', r.token)
    router.push('/')
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.wrap {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 18px;
  padding: 24px 16px;
  background:
    radial-gradient(600px 320px at 15% 10%, rgba(124, 92, 252, 0.14), transparent 60%),
    radial-gradient(520px 300px at 85% 85%, rgba(14, 148, 181, 0.1), transparent 60%),
    var(--bg);
}
.box {
  width: 100%;
  max-width: 380px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 32px 28px 28px;
  box-shadow: 0 12px 40px rgba(23, 26, 35, 0.08);
}
.hd { text-align: center; margin-bottom: 22px; }
.mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 46px;
  height: 46px;
  border-radius: 13px;
  background: linear-gradient(135deg, var(--brand), #9d84ff);
  color: #fff;
  font-size: 22px;
  font-weight: 800;
  box-shadow: 0 6px 16px rgba(124, 92, 252, 0.35);
}
.hd h2 { margin: 12px 0 3px; font-size: 18px; color: var(--ink); letter-spacing: -0.01em; }
.hd p { margin: 0; font-size: 12px; color: var(--ink-3); }
.submit { width: 100%; font-weight: 600; }
.foot { margin: 0; font-size: 12px; color: var(--ink-3); }
</style>
