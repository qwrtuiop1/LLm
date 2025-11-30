/**
 * 用户状态管理
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('user', () => {
  // 状态
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || null)

  // Actions
  function setUser(userData) {
    user.value = userData
  }

  function setToken(tokenValue) {
    token.value = tokenValue
    if (tokenValue) {
      localStorage.setItem('token', tokenValue)
    } else {
      localStorage.removeItem('token')
    }
  }

  function logout() {
    user.value = null
    setToken(null)
  }

  function isAuthenticated() {
    return !!token.value
  }

  return {
    // 状态
    user,
    token,
    // Actions
    setUser,
    setToken,
    logout,
    isAuthenticated
  }
})

