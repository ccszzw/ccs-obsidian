import { request } from './request.js'

export function loginByWeixin() {
  return new Promise((resolve, reject) => {
    uni.login({
      provider: 'weixin',
      success: async (res) => {
        try {
          const data = await request({
            url: '/api/auth/wxlogin',
            method: 'POST',
            data: { code: res.code }
          })
          uni.setStorageSync('token', data.access_token)
          resolve(data)
        } catch (e) {
          reject(e)
        }
      },
      fail: reject
    })
  })
}

export function getMe() {
  return request({ url: '/api/auth/me' })
}
