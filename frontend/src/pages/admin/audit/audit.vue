<template>
  <view class="page">
    <view class="toolbar">
      <button class="refresh" size="mini" @tap="load">刷新</button>
    </view>

    <view v-for="d in list" :key="d.id" class="card">
      <view class="score-row">
        <text class="score">相似度 {{ (d.total_score * 100).toFixed(0) }}%</text>
        <text class="rec-time">{{ formatTime(d.created_at) }}</text>
      </view>
      <view class="reason" v-if="d.ai_reason">AI: {{ d.ai_reason }}</view>

      <view class="compare">
        <view class="side" @tap="goDetail(d.source_message_id)">
          <text class="side-label">新留言 #{{ d.source_message_id }}</text>
          <text class="side-title">{{ sourceTitle(d.source_message_id) }}</text>
          <text class="side-content">{{ sourceContent(d.source_message_id) }}</text>
        </view>
        <view class="vs">VS</view>
        <view class="side" @tap="goDetail(d.target_message_id)">
          <text class="side-label">已有留言 #{{ d.target_message_id }}</text>
          <text class="side-title">{{ targetTitle(d.target_message_id) }}</text>
          <text class="side-content">{{ targetContent(d.target_message_id) }}</text>
        </view>
      </view>

      <view class="metrics">
        <text class="metric">文本 {{ (d.text_score * 100).toFixed(0) }}%</text>
        <text class="metric">图片 {{ (d.image_score * 100).toFixed(0) }}%</text>
        <text class="metric">距离 {{ formatDistance(d.location_distance) }}</text>
      </view>

      <view class="actions">
        <button class="btn merge" @tap="doMerge(d)">合并到主留言</button>
        <button class="btn ignore" @tap="doIgnore(d)">忽略</button>
      </view>
    </view>

    <view v-if="!loading && list.length === 0" class="empty">暂无待处理的重复提醒</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { fetchPendingDuplicates, mergeMessages, ignoreDuplicate } from '../../../api/admin.js'
import { fetchMessage } from '../../../api/message.js'
import { formatTime, formatDistance } from '../../../utils/auth.js'

const list = ref([])
const loading = ref(false)
const msgCache = new Map()

function getMsg(id) {
  if (!msgCache.has(id)) {
    msgCache.set(id, null)
    fetchMessage(id)
      .then((d) => msgCache.set(id, d))
      .catch(() => msgCache.set(id, null))
  }
  return msgCache.get(id)
}
const sourceTitle = (id) => getMsg(id)?.title || '加载中...'
const sourceContent = (id) => getMsg(id)?.content || ''
const targetTitle = (id) => getMsg(id)?.title || '加载中...'
const targetContent = (id) => getMsg(id)?.content || ''

function load() {
  loading.value = true
  fetchPendingDuplicates({ page_size: 50 })
    .then((d) => {
      list.value = d.items || []
      list.value.forEach((x) => {
        getMsg(x.source_message_id)
        getMsg(x.target_message_id)
      })
    })
    .finally(() => (loading.value = false))
}

function doMerge(d) {
  uni.showModal({
    title: '确认合并',
    content: `将留言 #${d.source_message_id} 合并到 #${d.target_message_id},之后保留主留言?`,
    success: async (res) => {
      if (!res.confirm) return
      try {
        await mergeMessages(d.target_message_id, d.source_message_id)
        uni.showToast({ title: '已合并', icon: 'success' })
        list.value = list.value.filter((x) => x.id !== d.id)
      } catch (e) {}
    }
  })
}

function doIgnore(d) {
  uni.showModal({
    title: '确认忽略',
    content: '忽略后该提醒不再出现',
    success: async (res) => {
      if (!res.confirm) return
      try {
        await ignoreDuplicate(d.id)
        uni.showToast({ title: '已忽略', icon: 'success' })
        list.value = list.value.filter((x) => x.id !== d.id)
      } catch (e) {}
    }
  })
}

function goDetail(id) {
  uni.navigateTo({ url: `/pages/detail/detail?id=${id}` })
}

onShow(load)
</script>

<style scoped lang="scss">
.page {
  padding: 20rpx;
}
.toolbar {
  margin-bottom: 16rpx;
  text-align: right;
}
.refresh {
  background: #4caf50;
  color: #fff;
}
.card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.04);
}
.score-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.score {
  font-size: 32rpx;
  font-weight: 700;
  color: #e6a23c;
}
.rec-time {
  font-size: 20rpx;
  color: #999;
}
.reason {
  margin-top: 8rpx;
  font-size: 24rpx;
  color: #666;
  background: #fdf6ec;
  padding: 10rpx 16rpx;
  border-radius: 8rpx;
}
.compare {
  display: flex;
  align-items: stretch;
  gap: 12rpx;
  margin-top: 16rpx;
}
.side {
  flex: 1;
  background: #f7f7f7;
  border-radius: 8rpx;
  padding: 12rpx;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
  min-height: 120rpx;
}
.vs {
  align-self: center;
  color: #999;
  font-size: 24rpx;
  font-weight: 600;
}
.side-label {
  font-size: 20rpx;
  color: #4caf50;
}
.side-title {
  font-size: 26rpx;
  font-weight: 600;
}
.side-content {
  font-size: 22rpx;
  color: #666;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.metrics {
  display: flex;
  gap: 16rpx;
  margin-top: 12rpx;
}
.metric {
  font-size: 20rpx;
  color: #999;
  background: #f0f0f0;
  padding: 4rpx 12rpx;
  border-radius: 6rpx;
}
.actions {
  display: flex;
  gap: 16rpx;
  margin-top: 16rpx;
}
.btn {
  flex: 1;
  font-size: 26rpx;
  border-radius: 40rpx;
}
.merge {
  background: #4caf50;
  color: #fff;
}
.ignore {
  background: #f5f5f5;
  color: #666;
}
.empty {
  text-align: center;
  color: #999;
  padding: 120rpx 0;
}
</style>
