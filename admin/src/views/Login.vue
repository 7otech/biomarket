<template>
  <div class="wrap">
    <el-card class="box" shadow="never">
      <div class="hd2">
        <div class="icon">⚙</div>
        <h2>管理后台登录</h2>
        <p>BioAgent 应用市场运营管理</p>
      </div>
      <el-form @submit.prevent="submit">
        <el-form-item>
          <el-input v-model="username" size="large" placeholder="管理员账号" @keydown.enter="submit" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="password" size="large" type="password" show-password placeholder="密码" @keydown.enter="submit" />
        </el-form-item>
        <el-button type="primary" size="large" style="width: 100%" :loading="loading" @click="submit">
          登 录
        </el-button>
      </el-form>
    </el-card>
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
.wrap { display: flex; justify-content: center; padding-top: 80px; }
.box { width: 380px; border-radius: 14px; }
.hd2 { text-align: center; margin-bottom: 18px; }
.hd2 .icon { font-size: 34px; }
.hd2 h2 { margin: 6px 0 2px; font-size: 18px; color: #171a23; }
.hd2 p { margin: 0; font-size: 12px; color: #98a1b0; }
</style>
