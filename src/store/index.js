import { defineStore } from 'pinia'

export const useNavigationStore = defineStore('nav', {
  state: () => ({
    showTopNav: true,
    showChapterNav: false
  })
})
