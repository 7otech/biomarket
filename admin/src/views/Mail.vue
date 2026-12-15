<template>
  <div>
    <h2 class="pg-title">邮件配置</h2>
    <el-row :gutter="16">
      <el-col :span="12">
        <el-card shadow="never" class="c">
          <template #header><b>SMTP 服务（环境变量配置）</b></template>
          <el-descriptions :column="1" border size="small">
            <el-descriptions-item label="主机">{{ cfg?.host || '—' }}</el-descriptions-item>
            <el-descriptions-item label="端口">{{ cfg?.port || '—' }}（SSL）</el-descriptions-item>
            <el-descriptions-item label="账号">{{ cfg?.user || '—' }}</el-descriptions-item>
            <el-descriptions-item label="密码">
              <el-tag size="small" :type="cfg?.password_set ? 'success' : 'danger'" effect="light">
                {{ cfg?.password_set ? '已配置' : '未配置' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="发件人">{{ cfg?.from || '—' }}</el-descriptions-item>
            <el-descriptions-item label="告警收件人">{{ cfg?.notify_to || '—' }}</el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag size="small" :type="cfg?.enabled ? 'success' : 'warning'" effect="light">
                {{ cfg?.enabled ? '可用' : '未启用（配置不完整）' }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
          <p class="tip">
            修改方式：biomarket/docker-compose.yml 的 market-backend 环境变量
            （SMTP_HOST / SMTP_PORT / SMTP_USER / SMTP_PASS / SMTP_FROM / ERROR_NOTIFY_TO），
            改后 <code>docker compose up -d</code> 重建后端。
          </p>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="never" class="c">
          <template #header><b>测试发送</b></template>
          <el-form label-width="80px" style="max-width: 380px">
            <el-form-item label="收件人">
              <el-input v-model="to" placeholder="you@example.com" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="sending" :disabled="!to" @click="send">发送测试邮件</el-button>
            </el-form-item>
          </el-form>
          <el-alert
            v-if="result"
            :type="result.ok ? 'success' : 'error'"
            :title="result.msg"
            :closable="false"
            style="margin-top: 8px"
          />
          <p class="tip">邮件用于：开发者注册欢迎信、忘记密码验证码、管理员重置密码通知、系统错误告警。</p>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { getMailConfig, sendMailTest } from '../api'

const cfg = ref(null)
const to = ref('')
const sending = ref(false)
const result = ref(null)

onMounted(async () => {
  try {
    cfg.value = await getMailConfig()
    to.value = cfg.value?.notify_to || ''
  } catch { /* 无权限 */ }
})

async function send() {
  sending.value = true
  result.value = null
  try {
    await sendMailTest(to.value)
    result.value = { ok: true, msg: `测试邮件已发送至 ${to.value}，请查收` }
  } catch (e) {
    result.value = { ok: false, msg: e?.response?.data?.detail || '发送失败' }
  } finally {
    sending.value = false
  }
}
</script>

<style scoped>
.pg-title { font-size: 18px; font-weight: 640; color: #171a23; margin: 0 0 16px; }
.c { border-radius: 14px; }
.tip { font-size: 12px; color: #98a1b0; margin-top: 12px; line-height: 1.7; }
.tip code { background: #f0f1f5; padding: 1px 6px; border-radius: 4px; }
</style>
