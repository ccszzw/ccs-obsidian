import { request } from './request.js'

export function fetchPendingDuplicates(params) {
  return request({ url: '/api/admin/duplicates', data: params })
}

export function ignoreDuplicate(recordId) {
  return request({ url: `/api/admin/duplicates/${recordId}/ignore`, method: 'POST' })
}

export function mergeMessages(primaryId, mergedId) {
  return request({
    url: '/api/admin/merge',
    method: 'POST',
    data: { primary_message_id: primaryId, merged_message_id: mergedId }
  })
}

export function adminListMessages(params) {
  return request({ url: '/api/admin/messages', data: params })
}

export function adminDeleteMessage(messageId) {
  return request({ url: `/api/admin/messages/${messageId}`, method: 'DELETE' })
}

export function adminListComments(params) {
  return request({ url: '/api/admin/comments', data: params })
}

export function blockComment(commentId) {
  return request({ url: `/api/admin/comments/${commentId}/block`, method: 'POST' })
}

export function unblockComment(commentId) {
  return request({ url: `/api/admin/comments/${commentId}/unblock`, method: 'POST' })
}

export function adminListUsers(params) {
  return request({ url: '/api/admin/users', data: params })
}

export function muteUser(userId, mutedUntil = null) {
  return request({
    url: `/api/admin/users/${userId}/mute`,
    method: 'POST',
    data: { user_id: userId, muted_until: mutedUntil }
  })
}

export function unmuteUser(userId) {
  return request({ url: `/api/admin/users/${userId}/unmute`, method: 'POST' })
}
