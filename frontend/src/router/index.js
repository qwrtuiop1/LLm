import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/chat'
  },
  {
    path: '/chat',
    name: 'Chat',
    component: () => import('@/views/Chat.vue')
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue')
  },
  {
    path: '/knowledge',
    name: 'KnowledgeGraph',
    component: () => import('@/views/KnowledgeGraph.vue')
  },
  {
    path: '/system',
    name: 'SystemLog',
    component: () => import('@/views/SystemLog.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

