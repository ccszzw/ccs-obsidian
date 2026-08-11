<template>
  <view class="page">
    <view class="search">
      <input v-model="keyword" placeholder="搜索昵称/ID" confirm-type="search" @confirm="load" />
      <button size="mini" class="search-btn" @tap="load">搜索</button>
    </view>

    <view v-for="u in list" :key="u.id" class="card">
      <view class="head">
        <text class="uid">#{{ u.id }}</text>
        <text class="role" :class="u.role">{{ u.role === 'admin' ? '管理员' : '用户' }}</text>
        <text class="status" :class="u.status">{{ u.status === 'muted' ? '已禁言' : '正常' }}</text>
      </view>
      <view class="openid">{{ u.openid }}</view>
      <view class="meta">
        <text class="muted-until" v-if="u.status === 'muted' && u.muted_until">
          禁言至 {{ formatTime(u.muted_until) }}
        </text>
        <view class="ops">
          <button v-if="u.status === 'normal'" class="op mute" size="mini" @tap="doMute(u)">禁言</button>
          <button v-else class="op unmute" size="mini" @tap="doUnmute(u)">解禁</button>
        </view>
      </view>
    </view>

    <view v-if="!loading && list.length === 0" class="empty">暂无用户</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { adminListUsers, muteUser, unmuteUser } from '../../../api/admin.js'
import { formatTime } from '../../../utils/auth.js'

const list = ref([])
const keyword = ref('')
const loading = ref(false)

function load() {
  loading.value = true
  adminListUsers({ keyword: keyword.value, page_size: 50 })
    .then((d) => (list.value = d.items || []))
    .finally(() => (loading.value = false))
}

function doMute(u) {
  uni.showModal({
    title: '确认禁言',
    content: `禁止用户 ${u.openid} 发布与评论?`,
    success: async (res) => {
      if (!res.confirm) return
      try {
        await muteUser(u.id)
        u.status = 'muted'
        uni.showToast({ title: '已禁言', icon: 'success' })
      } catch (e) {}
    }
  })
}

function doUnmute(u) {
  uni.showModal({
    title: '确认解禁',
    content: `恢复用户 ${u.openid} 的发布权限?`,
    success: async (res) => {
      if (!res.confirm) return
      try {
        await unmuteUser(u.id)
        u.status = 'normal'
        u.muted_until = null
        uni.showToast({ title: '已解禁', icon: 'success' })
      } catch (e) {}
    }
  })
}

onShow(load)
</script>

<style scoped lang="scss">
.page {
  padding: 20rpx;
}
.search {
  display: flex;
  gap: 12rpx;
  margin-bottom: 20rpx;
}
.search input {
  flex: 1;
  background: #fff;
  border-radius: 40rpx;
  padding: 12rpx 24rpx;
  font-size: 26rpx;
}
.search-btn {
  background: #4caf50;
  color: #fff;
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
  gap: 16rpx;
}
.uid {
  font-size: 22rpx;
  color: #999;
}
.role {
  font-size: 20rpx;
  padding: 4rpx 12rpx;
  border-radius: 6rpx;
}
.role.user {
  color: #4caf50;
  background: #f0f9eb;
}
.role.admin {
  color: #e6a23c;
  background: #fdf6ec;
}
.status {
  font-size: 20rpx;
  padding: 4rpx 12rpx;
  border-radius: 6rpx;
}
.status.normal {
  color: #67c23a;
  background: #f0f9eb;
}
.status.muted {
  color: #f56c6c;
  background: #fef0f0;
}
.openid {
  margin-top: 12rpx;
  font-size: 24rpx;
  color: #666;
  word-break: break-all;
}
.meta {
  margin-top: 12rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.muted-until {
  font-size: 22rpx;
  color: #f56c6c;
}
.op {
  margin: 0;
  color: #fff;
  font-size: 22rpx;
}
.op.mute {
  background: #f56c6c;
}
.op.unmute {
  background: #67c23a;
}
.empty {
  text-align: center;
  color: #999;
  padding: 120rpx 0;
}
</style>
