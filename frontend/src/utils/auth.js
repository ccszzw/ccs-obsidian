import { loginByWeixin } from '../api/auth.js'

export async function ensureLogin() {
  if (uni.getStorageSync('token')) return
  try {
    await loginByWeixin()
  } catch (e) {
    console.error('登录失败', e)
  }
}

export function logout() {
  uni.removeStorageSync('token')
}

export function requireLogin() {
  if (uni.getStorageSync('token')) return true
  uni.showModal({
    title: '未登录',
    content: '请先完成微信授权登录',
    confirmText: '去登录',
    success: (res) => {
      if (res.confirm) ensureLogin()
    }
  })
  return false
}

export function formatTime(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

export function formatDistance(m) {
  if (m == null) return ''
  return m < 1000 ? `${Math.round(m)}m` : `${(m / 1000).toFixed(1)}km`
}
