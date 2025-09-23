import { createRouter, createWebHistory } from 'vue-router'
import ChatView from '../views/ChatView.vue'
import ImageAnalysisView from '../views/ImageAnalysisView.vue'

const routes = [
  {
    path: '/',
    name: 'Chat',
    component: ChatView
  },
  {
    path: '/chat/:conversationId?',
    name: 'ChatWithId',
    component: ChatView,
    props: true
  },
  {
    path: '/image-analysis',
    name: 'ImageAnalysis',
    component: ImageAnalysisView
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router