import { createRouter, createWebHistory } from 'vue-router'
import Login from './views/Login.vue'
import Dashboard from './views/Dashboard.vue'
import Content from './views/Content.vue'
import Developers from './views/Developers.vue'
import Admins from './views/Admins.vue'
import Roles from './views/Roles.vue'
import Logs from './views/Logs.vue'
import Mail from './views/Mail.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/login', name: 'login', component: Login },
    { path: '/dashboard', component: Dashboard, meta: { auth: true } },
    { path: '/content/:kind', component: Content, meta: { auth: true } },
    { path: '/developers', component: Developers, meta: { auth: true } },
    { path: '/admins', component: Admins, meta: { auth: true } },
    { path: '/roles', component: Roles, meta: { auth: true } },
    { path: '/logs/:type', component: Logs, meta: { auth: true } },
    { path: '/mail', component: Mail, meta: { auth: true } },
  ],
})
router.beforeEach((to) => {
  if (to.meta.auth && !localStorage.getItem('biomarket_admin_token')) return '/login'
})
export default router
