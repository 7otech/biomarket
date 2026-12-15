<template>
  <nav class="snav">
    <router-link to="/dashboard" class="ni" :class="{ on: isActive('/dashboard') }" @click="$emit('navigate')">
      <svg viewBox="0 0 24 24" v-html="icons.dashboard"></svg>
      <span>概览</span>
    </router-link>

    <template v-for="g in groups" :key="g.title">
      <div class="grp">{{ g.title }}</div>
      <router-link
        v-for="m in g.items"
        :key="m.path"
        :to="m.path"
        class="ni"
        :class="{ on: isActive(m.path), dis: m.perm && !hasPerm(m.perm) }"
        @click="onItemClick(m, $event)"
      >
        <svg viewBox="0 0 24 24" v-html="icons[m.icon]"></svg>
        <span>{{ m.label }}</span>
      </router-link>
    </template>
  </nav>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const props = defineProps({ me: { type: Object, default: null } })
const emit = defineEmits(['navigate'])
const route = useRoute()

/* lucide 风格线性图标（stroke=currentColor 由 CSS 控制） */
const icons = {
  dashboard: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  flask: '<path d="M9 3h6"/><path d="M10 3v5.2L4.9 17.6A2 2 0 0 0 6.7 20.6h10.6a2 2 0 0 0 1.8-3L14 8.2V3"/><path d="M7.5 14h9"/>',
  bolt: '<path d="M13 2 4.5 13.5H11l-1.5 8.5L18.5 10.5H12L13 2z"/>',
  plug: '<path d="M9 7V2.5M15 7V2.5"/><path d="M7 7h10v4.5a5 5 0 0 1-10 0V7z"/><path d="M12 16.5V22"/>',
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  shield: '<path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/>',
  key: '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m11.8 11.2 8.7-8.7"/><path d="m15.5 7.5 3 3L22 7l-3-3"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8M16 17H8M10 9H8"/>',
  lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  mail: '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
}

const groups = [
  {
    title: '内容管理',
    items: [
      { path: '/content/experts', label: '专家', icon: 'flask', perm: 'content.expert.manage' },
      { path: '/content/skills', label: '技能', icon: 'bolt', perm: 'content.skill.manage' },
      { path: '/content/connectors', label: '连接器', icon: 'plug', perm: 'content.connector.manage' },
    ],
  },
  {
    title: '用户与权限',
    items: [
      { path: '/developers', label: '开发者', icon: 'users', perm: 'user.developer.manage' },
      { path: '/admins', label: '管理员', icon: 'shield', perm: 'user.admin.manage' },
      { path: '/roles', label: '角色权限', icon: 'key', perm: 'user.rbac.manage' },
    ],
  },
  {
    title: '系统管理',
    items: [
      { path: '/logs/admin', label: '操作日志', icon: 'file', perm: 'system.log.view' },
      { path: '/logs/login', label: '登录日志', icon: 'lock', perm: 'system.log.view' },
      { path: '/mail', label: '邮件配置', icon: 'mail', perm: 'system.mail.manage' },
    ],
  },
]

const perms = computed(() => new Set(props.me?.permissions ?? []))
function hasPerm(code) {
  return props.me?.role === 'super' || perms.value.has(code)
}
function isActive(path) {
  if (path === '/dashboard') return route.path === '/' || route.path === '/dashboard'
  return route.path === path
}
function onItemClick(m, e) {
  if (m.perm && !hasPerm(m.perm)) {
    e.preventDefault()
    return
  }
  emit('navigate')
}
</script>

<style scoped>
.snav { display: flex; flex-direction: column; gap: 2px; padding: 6px 12px; overflow-y: auto; flex: 1; }
.grp {
  margin: 14px 8px 4px;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.08em;
  color: var(--ink-3);
}
.ni {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: 8px;
  font-size: 14.5px;
  color: var(--ink-2);
  text-decoration: none;
  transition: background 0.15s ease, color 0.15s ease;
}
.ni:hover { background: #f3f4f8; color: var(--ink); text-decoration: none; }
.ni.on { background: var(--brand-soft); color: var(--brand); font-weight: 600; }
.ni.dis { opacity: 0.4; cursor: not-allowed; }
.ni svg {
  width: 17px;
  height: 17px;
  flex-shrink: 0;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}
</style>
