import { createRouter, createWebHistory } from 'vue-router'
import ChatView from '../views/ChatView.vue'
import DataView from '../views/DataView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'chat',
      component: ChatView,
      meta: { title: '智析对话' }
    },
    {
      path: '/data',
      name: 'data',
      component: DataView,
      meta: { title: '数据分析' }
    }
  ]
})

export default router