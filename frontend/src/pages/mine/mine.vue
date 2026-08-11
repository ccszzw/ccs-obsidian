<template>
  <view class="page">
    <view class="card profile">
      <image class="avatar" src="/static/avatar.png" mode="aspectFill" v-if="me" />
      <view class="profile-info">
        <view class="nickname">{{ me?.nickname || '微信用户' }}</view>
        <view class="openid">ID: {{ me?.openid || '-' }}</view>
      </view>
    </view>

    <view class="card">
      <view class="sec-title">我的留言</view>      <view v-for="m in myMessages" :key="m.id" class="row" @tap="goDetail(m.id)">
        <view class="row-main">
          <view class="row-title">{{ m.title }}</view>
          <view class="row-status">
            <text class="badge" v-if="m.ai_dup_status === 'pending'">AI 待审核</text>
            <text class="badge dup" v-else-if="m.ai_dup_status === 'duplicate'">重复</text>
            <text class="badge ok" v-else-if="m.ai_dup_status === 'not_duplicate'">无重复</text>
            <text class="row-time">{{ formatTime(m.created_at) }}</text>
          </view>
        </view>
        <view class="row-del" @tap.stop="delMessage(m)">删除</view>
      </view>
      <view v-if="!myMessages.length" class="empty">还没有发布过留言</view>
    </view>

    <view class="card admin-entry" v-if="isAdmin" @tap="goAdmin">
      <text class="admin-icon">🔒</text>
      <text class="admin-text">管理员入口</text>
      <text class="admin-arrow">›</text>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { getMe } from '../../api/auth.js'
import { fetchMyMessages, deleteMessage } from '../../api/message.js'
import { requireLogin, formatTime } from '../../utils/auth.js'

const me = ref(null)
const myMessages = ref([])
const isAdmin = ref(false)

onShow(() => {
  requireLogin()
  getMe()
    .then((d) => {
      me.value = d
      isAdmin.value = d.role === 'admin'
    })
    .catch(() => {})
  fetchMyMessages()
    .then((d) => (myMessages.value = d.items || []))
    .catch(() => {})
})

function goAdmin() {
  uni.navigateTo({ url: '/pages/admin/home/home' })
}

function goDetail(id) {
  uni.navigateTo({ url: `/pages/detail/detail?id=${id}` })
}

function delMessage(m) {
  uni.showModal({
    title: '确认删除',
    content: '删除后不可恢复',
    success: async (res) => {
      if (res.confirm) {
        await deleteMessage(m.id)
        myMessages.value = myMessages.value.filter((x) => x.id !== m.id)
        uni.showToast({ title: '已删除', icon: 'success' })
      }
    }
  })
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
.profile {
  display: flex;
  align-items: center;
  gap: 20rpx;
}
.avatar {
  width: 100rpx;
  height: 100rpx;
  border-radius: 50%;
  background: #eee;
}
.nickname {
  font-size: 32rpx;
  font-weight: 600;
}
.openid {
  font-size: 22rpx;
  color: #999;
  margin-top: 8rpx;
}
.sec-title {
  font-size: 30rpx;
  font-weight: 600;
  margin-bottom: 12rpx;
}
.row {
  display: flex;
  align-items: center;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f5f5f5;
}
.row-main {
  flex: 1;
}
.row-title {
  font-size: 28rpx;
  font-weight: 500;
}
.row-status {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-top: 8rpx;
}
.row-time {
  font-size: 20rpx;
  color: #999;
}
.badge {
  font-size: 18rpx;
  color: #e6a23c;
  background: #fdf6ec;
  padding: 2rpx 10rpx;
  border-radius: 6rpx;
}
.badge.dup {
  color: #f56c6c;
  background: #fef0f0;
}
.badge.ok {
  color: #67c23a;
  background: #f0f9eb;
}
.row-del {
  color: #f56c6c;
  font-size: 24rpx;
  padding: 8rpx 16rpx;
}
.empty {
  color: #999;
  font-size: 24rpx;
  text-align: center;
  padding: 40rpx 0;
}
.admin-entry {
  display: flex;
  align-items: center;
  gap: 16rpx;
  color: #666;
}
.admin-icon {
  font-size: 36rpx;
}
.admin-text {
  flex: 1;
  font-size: 28rpx;
  font-weight: 500;
}
.admin-arrow {
  color: #ccc;
  font-size: 32rpx;
}
</style>
