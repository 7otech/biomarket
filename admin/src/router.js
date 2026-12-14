import { createRouter, createWebHistory } from 'vue-router'
import Login from './views/Login.vue'
import Tables from './views/Tables.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'tables', component: Tables, meta: { auth: true } },
    { path: '/login', name: 'login', component: Login },
  ],
})
router.beforeEach((to) => {
  if (to.meta.auth && !localStorage.getItem('biomarket_admin_token')) return '/login'
})
export default router
