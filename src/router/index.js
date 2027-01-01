import { createRouter, createWebHistory } from 'vue-router'
import { useAccountStore } from '@/store/account'
import { useChapterStore } from '@/store/chapter'
import HomeView from '@/views/HomeView.vue'
import ChapterView from '@/views/ChapterView.vue'

// Menus show the situation at the point the reader has reached, so they need a chapter.
const menu = { menu: true }

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/book/:book(\\d+)/chapter/:number(\\d+)', name: 'chapter', component: ChapterView },
  { path: '/character', name: 'character', component: () => import('@/views/menus/CharacterSheet.vue'), meta: menu },
  { path: '/skills', name: 'skills', component: () => import('@/views/menus/SkillSheet.vue'), meta: menu },
  { path: '/quests', name: 'quests', component: () => import('@/views/menus/QuestLog.vue'), meta: menu },
  { path: '/achievements', name: 'achievements', component: () => import('@/views/menus/AchievementLog.vue'), meta: menu },
  { path: '/pacts', name: 'pacts', component: () => import('@/views/menus/PactPage.vue'), meta: menu },
  { path: '/paragons', name: 'paragons', component: () => import('@/views/menus/ParagonPage.vue'), meta: menu },
  { path: '/signup', name: 'signup', component: () => import('@/views/userarea/SignUp.vue') },
  { path: '/login', name: 'login', component: () => import('@/views/userarea/LogIn.vue') },
  {
    path: '/account',
    name: 'account',
    component: () => import('@/views/userarea/MyAccount.vue'),
    meta: { requiresLogin: true }
  },
  {
    path: '/account/create-chapter',
    name: 'create-chapter',
    component: () => import('@/views/userarea/TextEditor.vue'),
    meta: { requiresLogin: true }
  },
  { path: '/graphs', name: 'graphs', component: () => import('@/views/userarea/GraphModelling.vue') },
  { path: '/:unknown(.*)*', redirect: '/' }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

router.beforeEach(async (to) => {
  const accountStore = useAccountStore()
  if (to.meta.requiresLogin) {
    await accountStore.ready()
    if (!accountStore.isAuthenticated) return { name: 'login', query: { to: to.path } }
  }
  if (to.meta.menu && !(await useChapterStore().ensureLoaded())) return { name: 'home' }
})

export default router
