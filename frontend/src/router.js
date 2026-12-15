import { createRouter, createWebHistory } from 'vue-router'
import Home from './views/Home.vue'
import Detail from './views/Detail.vue'
import Developer from './views/Developer.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'home', component: Home },
    { path: '/item/:kind/:slug', name: 'detail', component: Detail },
    { path: '/dev/:id', name: 'developer', component: Developer },
  ],
})
