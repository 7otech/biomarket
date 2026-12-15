<template>
  <div class="layout">
    <!-- 左侧菜单（分组导航） -->
    <aside class="side">
      <div class="brand">⚙ 市场管理后台</div>
      <el-menu :default-active="activeMenu" router class="menu">
        <el-menu-item index="/dashboard">📊 概览</el-menu-item>
        <el-menu-item-group v-for="g in menuGroups" :key="g.title">
          <template #title>
            <span class="grp">{{ g.title }}</span>
          </template>
          <el-menu-item v-for="m in g.items" :key="m.path" :index="m.path" :disabled="m.perm && !hasPerm(m.perm)">
            {{ m.icon }} {{ m.label }}
          </el-menu-item>
        </el-menu-item-group>
      </el-menu>
      <div class="side-ft">
        <div class="me">
          <div class="me-name">👤 {{ me?.nickname || me?.username || '—' }}</div>
          <div class="me-role">{{ me?.role === 'super' ? '超级管理员' : me?.role }}</div>
        </div>
        <el-button size="small" plain style="width: 100%" @click="pwdOpen = true">修改密码</el-button>
        <el-button size="small" plain style="width: 100%; margin: 6px 0 0" @click="logout">退出登录</el-button>
      </div>
    </aside>
    <main class="main">
      <router-view :key="$route.fullPath" />
    </main>

    <el-dialog v-model="pwdOpen" title="修改密码" width="420px">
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

const route = useRoute()
const router = useRouter()
const me = ref(null)
const pwdOpen = ref(false)
const pwdSaving = ref(false)
const pwdForm = ref({ old: '', next: '' })

const menuGroups = [
  {
    title: '内容管理',
    items: [
      { path: '/content/experts', label: '专家', icon: '🧬', perm: 'content.expert.manage' },
      { path: '/content/skills', label: '技能', icon: '⚡', perm: 'content.skill.manage' },
      { path: '/content/connectors', label: '连接器', icon: '🔌', perm: 'content.connector.manage' },
    ],
  },
  {
    title: '用户与权限',
    items: [
      { path: '/developers', label: '开发者', icon: '👤', perm: 'user.developer.manage' },
      { path: '/admins', label: '管理员', icon: '🛡', perm: 'user.admin.manage' },
      { path: '/roles', label: '角色权限', icon: '🔑', perm: 'user.rbac.manage' },
    ],
  },
  {
    title: '系统管理',
    items: [
      { path: '/logs/admin', label: '操作日志', icon: '📜', perm: 'system.log.view' },
      { path: '/logs/login', label: '登录日志', icon: '🔐', perm: 'system.log.view' },
      { path: '/mail', label: '邮件配置', icon: '✉️', perm: 'system.mail.manage' },
    ],
  },
]

const activeMenu = computed(() => '/' + route.path.split('/').slice(1, 3).join('/'))
const perms = computed(() => new Set(me.value?.permissions ?? []))
function hasPerm(code) {
  return me.value?.role === 'super' || perms.value.has(code)
}

async function loadMe() {
  try {
    me.value = await getMe()
  } catch {
    me.value = null
  }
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
body {
  margin: 0;
  background: #f5f6fa;
  font-family: -apple-system, 'PingFang SC', 'Microsoft YaHei', 'Segoe UI', sans-serif;
}
.layout { display: flex; min-height: 100vh; }
.side {
  width: 216px;
  flex-shrink: 0;
  background: #fff;
  border-right: 1px solid #e7e9f0;
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  height: 100vh;
}
.brand {
  font-size: 15px;
  font-weight: 640;
  color: #171a23;
  padding: 16px 18px 10px;
}
.menu { border-right: none; flex: 1; overflow-y: auto; }
.grp { font-size: 11px; color: #98a1b0; letter-spacing: 0.06em; }
.side-ft { padding: 12px; border-top: 1px solid #eef0f5; }
.me { margin-bottom: 10px; }
.me-name { font-size: 13px; font-weight: 560; color: #171a23; }
.me-role { font-size: 11px; color: #98a1b0; }
.main { flex: 1; min-width: 0; padding: 20px; }
</style>
