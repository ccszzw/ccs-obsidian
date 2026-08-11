<template>
  <view class="page">
    <view v-if="!checked" class="empty">权限校验中...</view>
    <view v-else-if="!isAdmin" class="no-perm">
      <text class="no-perm-icon">🔒</text>
      <text class="no-perm-text">无管理员权限</text>
      <button class="retry" size="mini" @tap="checkRole">重新校验</button>
    </view>
    <view v-else>
      <view class="card header">
        <view class="title">管理员工作台</view>
        <view class="sub">ID: {{ me.openid }}</view>
      </view>
      <view class="menu">
        <view class="menu-item" @tap="go('audit')">
          <text class="menu-icon">🔁</text>
          <text class="menu-name">审核工作台</text>
          <text class="menu-desc">处理 AI 重复提醒</text>
        </view>
        <view class="menu-item" @tap="go('messages')">
          <text class="menu-icon">📝</text>
          <text class="menu-name">留言管理</text>
          <text class="menu-desc">搜索、删除留言</text>
        </view>
        <view class="menu-item" @tap="go('comments')">
          <text class="menu-icon">💬</text>
          <text class="menu-name">评论管理</text>
          <text class="menu-desc">屏蔽不当评论</text>
        </view>
        <view class="menu-item" @tap="go('users')">
          <text class="menu-icon">👤</text>
          <text class="menu-name">用户管理</text>
          <text class="menu-desc">禁言 / 解禁用户</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { getMe } from '../../../api/auth.js'
import { requireLogin } from '../../../utils/auth.js'

const me = ref(null)
const isAdmin = ref(false)
const checked = ref(false)

function checkRole() {
  checked.value = false
  requireLogin()
  getMe()
    .then((d) => {
      me.value = d
      isAdmin.value = d.role === 'admin'
    })
    .catch(() => (isAdmin.value = false))
    .finally(() => (checked.value = true))
}

function go(name) {
  uni.navigateTo({ url: `/pages/admin/${name}/${name}` })
}

onShow(checkRole)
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
.header .title {
  font-size: 36rpx;
  font-weight: 600;
}
.header .sub {
  font-size: 22rpx;
  color: #999;
  margin-top: 8rpx;
  word-break: break-all;
}
.menu-item {
  background: #fff;
  border-radius: 16rpx;
  padding: 28rpx 24rpx;
  margin-bottom: 20rpx;
  display: flex;
  align-items: center;
  gap: 20rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.04);
}
.menu-icon {
  font-size: 44rpx;
}
.menu-name {
  font-size: 30rpx;
  font-weight: 600;
}
.menu-desc {
  flex: 1;
  text-align: right;
  font-size: 24rpx;
  color: #999;
}
.no-perm {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 160rpx;
  gap: 24rpx;
}
.no-perm-icon {
  font-size: 72rpx;
}
.no-perm-text {
  color: #666;
}
.retry {
  background: #4caf50;
  color: #fff;
}
.empty {
  text-align: center;
  color: #999;
  padding-top: 200rpx;
}
</style>
