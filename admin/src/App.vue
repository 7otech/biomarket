<template>
  <!-- 登录页不套后台壳 -->
  <router-view v-if="isLogin" />

  <div v-else class="layout">
    <!-- 桌面侧边栏 -->
    <aside class="side">
      <div class="brand">
        <span class="brand-mark">B</span>
        <div class="brand-txt">
          <b>BioAgent 应用市场</b>
          <span>运营管理后台</span>
        </div>
      </div>
      <SideNav :me="me" />
      <div class="side-ft">
        <el-dropdown trigger="click" placement="top-end" @command="onUserCmd">
          <button class="me" type="button">
            <span class="avatar">{{ avatarText }}</span>
            <span class="me-txt">
              <b>{{ me?.nickname || me?.username || '—' }}</b>
              <i>{{ me?.role === 'super' ? '超级管理员' : me?.role || ' ' }}</i>
            </span>
            <svg class="chev" viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></svg>
          </button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="pwd">修改密码</el-dropdown-item>
              <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </aside>

    <!-- 移动端抽屉菜单 -->
    <el-drawer v-model="drawer" direction="ltr" size="260px" :with-header="false" class="nav-drawer">
      <div class="brand">
        <span class="brand-mark">B</span>
        <div class="brand-txt">
          <b>BioAgent 应用市场</b>
          <span>运营管理后台</span>
        </div>
      </div>
      <SideNav :me="me" @navigate="drawer = false" />
    </el-drawer>

    <div class="body">
      <!-- 移动端顶栏 -->
      <header class="topbar">
        <button class="burger" type="button" aria-label="打开菜单" @click="drawer = true">
          <svg viewBox="0 0 24 24"><path d="M3 6h18M3 12h18M3 18h18"/></svg>
        </button>
        <span class="brand-mark sm">B</span>
        <b class="topbar-title">BioAgent 市场后台</b>
        <span class="spacer"></span>
        <el-dropdown trigger="click" @command="onUserCmd">
          <button class="me flat" type="button">
            <span class="avatar sm">{{ avatarText }}</span>
          </button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="pwd">修改密码</el-dropdown-item>
              <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </header>

      <main class="main">
        <router-view :key="$route.fullPath" />
      </main>
    </div>

    <el-dialog v-model="pwdOpen" title="修改密码" width="min(420px, 92vw)">
      <el-form label-width="80px">
        <el-form-item label="原密码"><el-input v-model="pwdForm.old" type="password" show-password /></el-form-item>
        <el-form-item label="新密码"><el-input v-model="pwdForm.next" type="password" show-password /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="pwdOpen = false">取消</el-button>
        <el-button type="primary" :loading="pwdSaving" @click="changePwd">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { changeMyPassword, getMe } from './api'
import SideNav from './components/SideNav.vue'

const route = useRoute()
const router = useRouter()
const me = ref(null)
const drawer = ref(false)
const pwdOpen = ref(false)
const pwdSaving = ref(false)
const pwdForm = ref({ old: '', next: '' })

const isLogin = computed(() => route.name === 'login')
const avatarText = computed(() => (me.value?.nickname || me.value?.username || 'A').slice(0, 1).toUpperCase())

async function loadMe() {
  try {
    me.value = await getMe()
  } catch {
    me.value = null
  }
}

function onUserCmd(cmd) {
  if (cmd === 'pwd') pwdOpen.value = true
  else if (cmd === 'logout') logout()
}

async function changePwd() {
  if (!pwdForm.value.old || pwdForm.value.next.length < 6) {
    ElMessage.warning('新密码至少 6 位')
    return
  }
  pwdSaving.value = true
  try {
    await changeMyPassword(pwdForm.value.old, pwdForm.value.next)
    ElMessage.success('密码已修改')
    pwdOpen.value = false
    pwdForm.value = { old: '', next: '' }
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '修改失败')
  } finally {
    pwdSaving.value = false
  }
}

function logout() {
  localStorage.removeItem('biomarket_admin_token')
  router.push('/login')
}

onMounted(loadMe)
</script>

<style>
.layout { display: flex; min-height: 100vh; }

/* ===== 侧边栏 ===== */
.side {
  width: 232px;
  flex-shrink: 0;
  background: #fff;
  border-right: 1px solid var(--line);
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  height: 100vh;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 16px 12px;
}
.brand-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--brand), #9d84ff);
  color: #fff;
  font-size: 17px;
  font-weight: 800;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(124, 92, 252, 0.35);
}
.brand-mark.sm { width: 28px; height: 28px; font-size: 14px; border-radius: 8px; }
.brand-txt { display: flex; flex-direction: column; line-height: 1.25; min-width: 0; }
.brand-txt b { font-size: 14px; color: var(--ink); white-space: nowrap; }
.brand-txt span { font-size: 11px; color: var(--ink-3); }

.side-ft { padding: 12px; border-top: 1px solid var(--line-soft); }
.me {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 8px 10px;
  border: none;
  border-radius: 10px;
  background: transparent;
  cursor: pointer;
  transition: background 0.15s ease;
  text-align: left;
}
.me:hover { background: #f3f4f8; }
.me.flat { padding: 4px; }
.avatar {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 14px;
  font-weight: 700;
  flex-shrink: 0;
}
.avatar.sm { width: 28px; height: 28px; font-size: 13px; }
.me-txt { display: flex; flex-direction: column; line-height: 1.3; min-width: 0; flex: 1; }
.me-txt b { font-size: 13px; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.me-txt i { font-style: normal; font-size: 11px; color: var(--ink-3); }
.chev { width: 14px; height: 14px; fill: none; stroke: var(--ink-3); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }

/* ===== 主体 ===== */
.body { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.main { flex: 1; padding: 22px 24px 40px; max-width: 1200px; width: 100%; margin: 0 auto; }

/* ===== 移动端 ===== */
.topbar {
  display: none;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  background: #fff;
  border-bottom: 1px solid var(--line);
  position: sticky;
  top: 0;
  z-index: 10;
}
.topbar .spacer { flex: 1; }
.topbar-title { font-size: 14px; color: var(--ink); }
.burger {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #fff;
  cursor: pointer;
}
.burger svg { width: 18px; height: 18px; fill: none; stroke: var(--ink-2); stroke-width: 2; stroke-linecap: round; }

@media (max-width: 900px) {
  .side { display: none; }
  .topbar { display: flex; }
  .main { padding: 16px 14px 40px; }
}
.nav-drawer .el-drawer__body { padding: 0; display: flex; flex-direction: column; }
</style>
