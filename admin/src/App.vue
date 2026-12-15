<template>
  <div class="page">
    <el-header class="hd" height="56px">
      <span class="logo">⚙ 市场管理后台</span>
      <span class="sub">BioAgent 应用市场运营管理</span>
      <el-button v-if="authed" size="small" plain style="margin-left: auto" @click="logout">退出</el-button>
    </el-header>
    <main class="main">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const authed = computed(() => !!localStorage.getItem('biomarket_admin_token'))

function logout() {
  localStorage.removeItem('biomarket_admin_token')
  router.push('/login')
}
</script>

<style>
body {
  margin: 0;
  background: #f5f6fa;
  font-family: -apple-system, 'PingFang SC', 'Microsoft YaHei', 'Segoe UI', sans-serif;
}
.page { min-height: 100vh; }
.hd {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #fff;
  border-bottom: 1px solid #e7e9f0;
  padding: 0 20px;
}
.logo { font-size: 16px; font-weight: 640; color: #171a23; }
.sub { font-size: 12px; color: #98a1b0; }
.main { max-width: 1240px; margin: 0 auto; padding: 20px; }
</style>
