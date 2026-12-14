import { createRouter, createWebHistory } from 'vue-router'
import Auth from './views/Auth.vue'
import Dashboard from './views/Dashboard.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'dashboard', component: Dashboard, meta: { auth: true } },
    { path: '/auth', name: 'auth', component: Auth },
  ],
})
router.beforeEach((to) => {
  if (to.meta.auth && !localStorage.getItem('biomarket_dev_token')) return '/auth'
})
export default router
