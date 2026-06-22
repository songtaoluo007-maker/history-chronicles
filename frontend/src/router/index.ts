import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/Home.vue')
  },
  {
    path: '/game/:eraId/:sceneId?',
    name: 'Game',
    component: () => import('../views/Game.vue')
  },
  {
    path: '/gallery',
    name: 'Gallery',
    component: () => import('../views/Gallery.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
