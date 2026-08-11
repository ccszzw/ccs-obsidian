<template>
  <view class="page">
    <view class="seg">
      <view class="seg-item" :class="{ on: status === '' }" @tap="setStatus('')">全部</view>
      <view class="seg-item" :class="{ on: status === 'normal' }" @tap="setStatus('normal')">正常</view>
      <view class="seg-item" :class="{ on: status === 'blocked' }" @tap="setStatus('blocked')">已屏蔽</view>
    </view>

    <view v-for="c in list" :key="c.id" class="card">
      <view class="head">
        <text class="cid">#{{ c.id }}</text>
        <text class="user">用户 {{ c.user_id }}</text>
        <text class="msg-link" @tap="viewDetail(c.message_id)">留言 #{{ c.message_id }} ›</text>
      </view>
      <view class="content">{{ c.content }}</view>
      <view class="meta">
        <text class="meta-item">{{ formatTime(c.created_at) }}</text>
        <view class="ops">
          <button v-if="c.status === 'normal'" class="op block" size="mini" @tap="toggle(c)">屏蔽</button>
          <button v-else class="op unblock" size="mini" @tap="toggle(c)">取消屏蔽</button>
        </view>
      </view>
    </view>

    <view v-if="!loading && list.length === 0" class="empty">暂无评论</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { adminListComments, blockComment, unblockComment } from '../../../api/admin.js'
import { formatTime } from '../../../utils/auth.js'

const list = ref([])
const status = ref('')
const loading = ref(false)

function setStatus(s) {
  status.value = s
  load()
}

function load() {
  loading.value = true
  adminListComments({ status: status.value, page_size: 50 })
    .then((d) => (list.value = d.items || []))
    .finally(() => (loading.value = false))
}

function toggle(c) {
  const fn = c.status === 'normal' ? blockComment : unblockComment
  const msg = c.status === 'normal' ? '确认屏蔽该评论?' : '确认取消屏蔽?'
  uni.showModal({
    title: '操作确认',
    content: msg,
    success: async (res) => {
      if (!res.confirm) return
      try {
        await fn(c.id)
        c.status = c.status === 'normal' ? 'blocked' : 'normal'
        uni.showToast({ title: '操作成功', icon: 'success' })
      } catch (e) {}
    }
  })
}

function viewDetail(id) {
  uni.navigateTo({ url: `/pages/detail/detail?id=${id}` })
}

onShow(load)
</script>

<style scoped lang="scss">
.page {
  padding: 20rpx;
}
.seg {
  display: flex;
  background: #fff;
  border-radius: 40rpx;
  padding: 6rpx;
  margin-bottom: 20rpx;
}
.seg-item {
  flex: 1;
  text-align: center;
  font-size: 26rpx;
  color: #666;
  padding: 10rpx 0;
  border-radius: 32rpx;
}
.seg-item.on {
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
.cid {
  font-size: 22rpx;
  color: #999;
}
.user {
  font-size: 24rpx;
  color: #666;
}
.msg-link {
  flex: 1;
  text-align: right;
  font-size: 22rpx;
  color: #4caf50;
}
.content {
  margin-top: 12rpx;
  font-size: 28rpx;
  color: #333;
}
.meta {
  margin-top: 12rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.meta-item {
  font-size: 22rpx;
  color: #999;
}
.op {
  margin: 0;
  color: #fff;
  font-size: 22rpx;
}
.op.block {
  background: #f56c6c;
}
.op.unblock {
  background: #67c23a;
}
.empty {
  text-align: center;
  color: #999;
  padding: 120rpx 0;
}
</style>
