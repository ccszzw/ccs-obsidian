import { request } from './request.js'

export function fetchMessages(params) {
  return request({ url: '/api/messages', data: params })
}

export function fetchMyMessages() {
  return request({ url: '/api/messages/my' })
}

export function fetchMessage(id) {
  return request({ url: `/api/messages/${id}` })
}

export function createMessage(data) {
  return request({ url: '/api/messages', method: 'POST', data })
}

export function deleteMessage(id) {
  return request({ url: `/api/messages/${id}`, method: 'DELETE' })
}

export function fetchDuplicates(messageId) {
  return request({ url: `/api/messages/${messageId}/duplicates` })
}
