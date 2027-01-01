import { defineStore } from 'pinia'
import api from '@/api'

let firstCheck

export const useAccountStore = defineStore('account', {
  state: () => ({ user: null }),
  getters: {
    isAuthenticated: (state) => state.user !== null
  },
  actions: {
    /** Ask the server once who is logged in. This also fetches the CSRF cookie. */
    ready() {
      firstCheck ??= api.get('auth/me/').then(({ data }) => { this.user = data.user }).catch(() => { firstCheck = null })
      return firstCheck
    },
    async login(email, password) {
      await this.ready()
      this.user = (await api.post('auth/login/', { email, password })).data
    },
    async signUp(email, password) {
      await this.ready()
      this.user = (await api.post('auth/signup/', { email, password })).data
    },
    async logout() {
      await api.post('auth/logout/')
      this.user = null
    }
  }
})
