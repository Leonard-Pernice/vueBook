import { defineStore } from 'pinia'
import api from '@/api'
import { playerSituation, situationAt } from '@/help/story'

const LAST_READ = 'lastRead'

export const useChapterStore = defineStore('chapter', {
  state: () => ({
    book: null,
    chapter: null,
    position: 0 // the paragraph the reader has reached
  }),
  getters: {
    current: (state) => state.chapter && playerSituation(situationAt(state.chapter, state.position), state.chapter.main_player),
    route: (state) => state.chapter && chapterRoute(state.book.id, state.chapter.number)
  },
  actions: {
    async load(bookId, number) {
      const [book, chapter] = await Promise.all([
        api.get(`books/${bookId}/`),
        api.get(`books/${bookId}/chapters/${number}/`)
      ])
      this.book = book.data
      this.chapter = chapter.data
      this.position = Number(localStorage.getItem(this.positionKey())) || 0
      localStorage.setItem(LAST_READ, JSON.stringify({ book: bookId, number }))
    },
    /** Load the last chapter that was read, for pages opened directly. Returns whether there is one. */
    async ensureLoaded() {
      if (this.chapter) return true
      const last = JSON.parse(localStorage.getItem(LAST_READ))
      if (!last) return false
      try {
        await this.load(last.book, last.number)
        return true
      } catch (error) {
        if (error.response?.status === 404) localStorage.removeItem(LAST_READ)
        return false
      }
    },
    /** After an import the loaded chapter may be outdated. */
    unload() {
      this.chapter = null
    },
    reach(position) {
      if (position === this.position) return
      this.position = position
      localStorage.setItem(this.positionKey(), position)
    },
    positionKey() {
      return `position:${this.book.id}:${this.chapter.number}`
    }
  }
})

export function chapterRoute(book, number) {
  return { name: 'chapter', params: { book, number } }
}
