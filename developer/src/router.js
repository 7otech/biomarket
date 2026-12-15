import { createRouter, createWebHistory } from 'vue-router'
import Auth from './views/Auth.vue'
import Dashboard from './views/Dashboard.vue'
import Profile from './views/Profile.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'dashboard', component: Dashboard, meta: { auth: true } },
    { path: '/profile', name: 'profile', component: Profile, meta: { auth: true } },
    { path: '/auth', name: 'auth', component: Auth },
  ],
})
router.beforeEach((to) => {
  const token = localStorage.getItem('biomarket_dev_token')
  if (to.meta.auth && !token) return '/auth'
  if (to.name === 'auth' && token) return '/'
})
export default router
