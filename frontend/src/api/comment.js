import { request } from './request.js'

export function fetchComments(messageId) {
  return request({ url: `/api/messages/${messageId}/comments` })
}

export function addComment(messageId, content) {
  return request({
    url: `/api/messages/${messageId}/comments`,
    method: 'POST',
    data: { content }
  })
}
