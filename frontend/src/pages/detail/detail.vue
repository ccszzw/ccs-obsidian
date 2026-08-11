<template>
  <view class="page">
    <view v-if="msg" class="card">
      <view class="head">
        <text class="title">{{ msg.title }}</text>
        <text class="badge" v-if="msg.ai_dup_status === 'pending'">AI 待审核</text>
        <text class="badge dup" v-else-if="msg.ai_dup_status === 'duplicate'">重复</text>
        <text class="badge ok" v-else-if="msg.ai_dup_status === 'not_duplicate'">无重复</text>
      </view>
      <view class="content">{{ msg.content || '暂无描述' }}</view>
      <view class="media" v-if="msg.media && msg.media.length">
        <image
          v-for="(img, i) in images"
          :key="'img' + i"
          class="media-img"
          :src="img.url"
          mode="aspectFill"
          @tap="previewImage(i)"
        />
        <view v-for="(v, i) in videos" :key="'vid' + i" class="media-video" @tap="playVideo(i)">
          ▶ 播放视频
        </view>
      </view>
      <view class="meta">
        <text class="meta-item">{{ msg.address_text || `${msg.latitude.toFixed(4)}, ${msg.longitude.toFixed(4)}` }}</text>
        <text class="meta-item">{{ formatTime(msg.created_at) }}</text>
      </view>
    </view>

    <view v-if="dups.length" class="card">
      <view class="dup-title">AI 相似留言提醒</view>
      <view v-for="d in dups" :key="d.id" class="dup-item" @tap="goDetail(d.target_message_id)">
        <view class="dup-head">
          <text class="dup-score">相似度 {{ (d.total_score * 100).toFixed(0) }}%</text>
          <text class="dup-reason" v-if="d.ai_reason">{{ d.ai_reason }}</text>
        </view>
        <view class="dup-meta">距离约 {{ formatDistance(d.location_distance) }} · 留言 #{{ d.target_message_id }}</view>
      </view>
    </view>

    <view class="card">
      <view class="comment-title">评论</view>
      <view v-for="c in comments" :key="c.id" class="comment">
        <view class="comment-content">{{ c.content }}</view>
        <view class="comment-meta">{{ formatTime(c.created_at) }}</view>
      </view>
      <view v-if="!comments.length" class="empty">暂无评论</view>
      <view class="comment-input">
        <input v-model="commentText" placeholder="友善评论..." @confirm="postComment" />
        <button class="comment-btn" size="mini" @tap="postComment">发送</button>
      </view>
    </view>

    <view class="foot-actions" v-if="msg && msg.user_id === me?.id">
      <button class="del-btn" @tap="delMessage">删除本人留言</button>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { fetchMessage, deleteMessage, fetchDuplicates } from '../../api/message.js'
import { fetchComments, addComment } from '../../api/comment.js'
import { getMe } from '../../api/auth.js'
import { requireLogin, formatTime, formatDistance } from '../../utils/auth.js'

const id = ref(null)
const msg = ref(null)
const comments = ref([])
const dups = ref([])
const commentText = ref('')
const me = ref(null)

const images = computed(() => (msg.value?.media || []).filter((m) => m.media_type === 'image'))
const videos = computed(() => (msg.value?.media || []).filter((m) => m.media_type === 'video'))

onLoad((options) => {
  id.value = Number(options.id)
})

onShow(async () => {
  requireLogin()
  try {
    me.value = await getMe()
  } catch (e) {}
  load()
})

function load() {
  fetchMessage(id.value).then((d) => {
    msg.value = d
    uni.setNavigationBarTitle({ title: d.title })
  })
  fetchComments(id.value).then((d) => (comments.value = d))
  fetchDuplicates(id.value)
    .then((d) => (dups.value = d.items || []))
    .catch(() => {})
}

function previewImage(i) {
  uni.previewImage({ current: i, urls: images.value.map((x) => x.url) })
}

function playVideo(i) {
  uni.previewMedia?.({
    sources: [{ url: videos.value[i].url }]
  })
}

async function postComment() {
  const text = commentText.value.trim()
  if (!text) return
  try {
    await addComment(id.value, text)
    commentText.value = ''
    fetchComments(id.value).then((d) => (comments.value = d))
  } catch (e) {}
}

function delMessage() {
  uni.showModal({
    title: '确认删除',
    content: '删除后不可恢复',
    success: async (res) => {
      if (res.confirm) {
        await deleteMessage(id.value)
        uni.showToast({ title: '已删除', icon: 'success' })
        setTimeout(() => uni.navigateBack(), 600)
      }
    }
  })
}

function goDetail(targetId) {
  uni.redirectTo({ url: `/pages/detail/detail?id=${targetId}` })
}
</script>

<style scoped lang="scss">
.page {
  padding: 20rpx;
}
.card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}
.head {
  display: flex;
  align-items: center;
  margin-bottom: 12rpx;
}
.title {
  font-size: 34rpx;
  font-weight: 600;
  flex: 1;
}
.badge {
  font-size: 20rpx;
  color: #e6a23c;
  background: #fdf6ec;
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
}
.badge.dup {
  color: #f56c6c;
  background: #fef0f0;
}
.badge.ok {
  color: #67c23a;
  background: #f0f9eb;
}
.content {
  font-size: 28rpx;
  color: #555;
  line-height: 1.6;
}
.media {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-top: 16rpx;
}
.media-img {
  width: 220rpx;
  height: 220rpx;
  border-radius: 8rpx;
}
.media-video {
  width: 220rpx;
  height: 220rpx;
  border-radius: 8rpx;
  background: #333;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
}
.meta {
  margin-top: 16rpx;
  display: flex;
  justify-content: space-between;
  font-size: 22rpx;
  color: #999;
}
.dup-title,
.comment-title {
  font-size: 30rpx;
  font-weight: 600;
  margin-bottom: 12rpx;
}
.dup-item {
  padding: 16rpx;
  background: #f7f7f7;
  border-radius: 8rpx;
  margin-bottom: 12rpx;
}
.dup-head {
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}
.dup-score {
  color: #e6a23c;
  font-size: 26rpx;
  font-weight: 600;
}
.dup-reason {
  font-size: 24rpx;
  color: #666;
}
.dup-meta {
  font-size: 22rpx;
  color: #999;
  margin-top: 6rpx;
}
.comment {
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}
.comment-content {
  font-size: 27rpx;
}
.comment-meta {
  font-size: 20rpx;
  color: #999;
  margin-top: 6rpx;
}
.empty {
  color: #999;
  font-size: 24rpx;
  text-align: center;
  padding: 24rpx 0;
}
.comment-input {
  display: flex;
  gap: 12rpx;
  margin-top: 16rpx;
}
.comment-input input {
  flex: 1;
  background: #f7f7f7;
  border-radius: 40rpx;
  padding: 12rpx 24rpx;
  font-size: 26rpx;
}
.comment-btn {
  background: #4caf50;
  color: #fff;
  border-radius: 40rpx;
}
.foot-actions {
  margin-top: 20rpx;
}
.del-btn {
  background: #f56c6c;
  color: #fff;
  border-radius: 44rpx;
}
</style>
