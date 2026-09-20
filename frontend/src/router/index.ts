import { createRouter, createWebHistory } from 'vue-router'
import Layout from '../layout/index.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      component: Layout,
      redirect: '/chat',
      children: [
        {
          path: 'chat',
          name: 'chat',
          component: () => import('../views/ChatView.vue'),
          meta: { title: '智析对话' }
        },
        {
          path: 'data',
          name: 'data',
          component: () => import('../views/DataView.vue'),
          meta: { title: '数据分析' }
        }
      ]
    },
    { path: '/:pathMatch(.*)*', redirect: '/chat' }
  ]
})

export default router
