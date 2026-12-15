<template>
  <div class="split">
    <!-- 左侧品牌面板（移动端隐藏） -->
    <aside class="panel">
      <div class="p-brand">
        <span class="mark">B</span>
        <div class="p-brand-txt">
          <b>BioAgent 应用市场</b>
          <span>运营管理后台</span>
        </div>
      </div>

      <div class="p-mid">
        <div class="p-caps">Marketplace Admin Console</div>
        <h1>让每一次上架与审核，<br />都有迹可循。</h1>
        <p>面向专家、技能与连接器的统一运营管理平台，记录每一个关键操作。</p>
        <ul>
          <li>内容管理 · 专家 / 技能 / 连接器上下架</li>
          <li>用户与权限 · 开发者 / 管理员 / RBAC 角色</li>
          <li>系统管理 · 操作日志 / 登录日志 / 邮件配置</li>
        </ul>
      </div>

      <div class="p-foot">BioAgent 应用市场 · 运营管理后台</div>
    </aside>

    <!-- 右侧表单 -->
    <main class="form-side">
      <div class="box">
        <div class="hd">
          <div class="hd-label">管理平台</div>
          <h2>欢迎回来</h2>
          <p>请使用您的管理账号登录</p>
        </div>
        <el-form @submit.prevent="submit">
          <el-form-item>
            <el-input v-model="username" size="large" placeholder="管理员账号" :prefix-icon="User" @keydown.enter="submit" />
          </el-form-item>
          <el-form-item>
            <el-input v-model="password" size="large" type="password" show-password placeholder="密码" :prefix-icon="Lock" @keydown.enter="submit" />
          </el-form-item>
          <el-button class="submit" type="primary" size="large" :loading="loading" @click="submit">
            登录管理平台
          </el-button>
        </el-form>
        <p class="tip">登录状态仅用于本次管理会话</p>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Lock, User } from '@element-plus/icons-vue'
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
.split { display: flex; min-height: 100vh; background: #fff; }

/* 左侧品牌面板 */
.panel {
  display: none;
  width: 44%;
  max-width: 620px;
  flex-direction: column;
  justify-content: space-between;
  padding: 44px 48px;
  background:
    radial-gradient(720px 400px at 88% -5%, rgba(124, 92, 252, 0.3), transparent 60%),
    radial-gradient(560px 340px at -8% 105%, rgba(14, 148, 181, 0.16), transparent 60%),
    linear-gradient(160deg, #101b30 0%, #18263f 100%);
}
@media (min-width: 960px) {
  .panel { display: flex; }
}
.p-brand { display: flex; align-items: center; gap: 12px; }
.mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: 11px;
  background: linear-gradient(135deg, var(--brand), #9d84ff);
  color: #fff;
  font-size: 17px;
  font-weight: 800;
  box-shadow: 0 6px 18px rgba(124, 92, 252, 0.35);
}
.p-brand-txt { display: flex; flex-direction: column; line-height: 1.3; }
.p-brand-txt b { font-size: 15px; color: #fff; }
.p-brand-txt span { font-size: 11px; color: rgba(255, 255, 255, 0.45); }

.p-mid .p-caps {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.3em;
  text-transform: uppercase;
  color: rgba(255, 255, 255, 0.35);
}
.p-mid h1 {
  margin: 18px 0 0;
  font-size: clamp(28px, 2.6vw, 38px);
  font-weight: 700;
  line-height: 1.28;
  letter-spacing: -0.01em;
  color: #fff;
}
.p-mid p {
  margin: 18px 0 0;
  max-width: 380px;
  font-size: 13.5px;
  line-height: 1.75;
  color: rgba(255, 255, 255, 0.55);
}
.p-mid ul {
  margin: 30px 0 0;
  padding: 0;
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 10px;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.72);
}
.p-mid li { border-left: 2px solid rgba(167, 139, 250, 0.7); padding-left: 12px; }
.p-foot { font-size: 11px; color: rgba(255, 255, 255, 0.35); }

/* 右侧表单 */
.form-side {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}
.box { width: 100%; max-width: 400px; }
.hd { margin-bottom: 30px; }
.hd-label { font-size: 12px; font-weight: 700; color: var(--brand); }
.hd h2 { margin: 8px 0 4px; font-size: 26px; font-weight: 700; letter-spacing: -0.01em; color: var(--ink); }
.hd p { margin: 0; font-size: 13px; color: var(--ink-3); }
.submit { width: 100%; font-weight: 600; }
.tip { margin-top: 18px; text-align: center; font-size: 12px; color: var(--ink-3); }
</style>
