<template>
  <view class="page">
    <view class="search">
      <input v-model="keyword" placeholder="搜索标题/内容" confirm-type="search" @confirm="search" />
      <button size="mini" class="search-btn" @tap="search">搜索</button>
    </view>

    <view v-for="m in list" :key="m.id" class="card">
      <view class="head">
        <text class="title">{{ m.title }}</text>
        <text class="status" :class="m.status">{{ statusText(m.status) }}</text>
      </view>
      <view class="content">{{ m.content || '暂无描述' }}</view>
      <view class="meta">
        <text class="meta-item">#{{ m.id }} · {{ formatTime(m.created_at) }}</text>
        <view class="ops">
          <button class="op" size="mini" @tap="viewDetail(m.id)">详情</button>
          <button class="op del" size="mini" @tap="delMessage(m)">删除</button>
        </view>
      </view>
    </view>

    <view v-if="!loading && list.length === 0" class="empty">暂无留言</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { adminListMessages, adminDeleteMessage } from '../../../api/admin.js'
import { formatTime } from '../../../utils/auth.js'

const list = ref([])
const keyword = ref('')
const loading = ref(false)

function load() {
  loading.value = true
  adminListMessages({ keyword: keyword.value, page_size: 50 })
    .then((d) => (list.value = d.items || []))
    .finally(() => (loading.value = false))
}

function search() {
  load()
}

function statusText(s) {
  return { active: '正常', merged: '已合并', deleted: '已删除' }[s] || s
}

function viewDetail(id) {
  uni.navigateTo({ url: `/pages/detail/detail?id=${id}` })
}

function delMessage(m) {
  uni.showModal({
    title: '确认删除',
    content: `将删除留言「${m.title}」`,
    success: async (res) => {
      if (!res.confirm) return
      try {
        await adminDeleteMessage(m.id)
        uni.showToast({ title: '已删除', icon: 'success' })
        list.value = list.value.filter((x) => x.id !== m.id)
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
  gap: 12rpx;
}
.title {
  flex: 1;
  font-size: 30rpx;
  font-weight: 600;
}
.status {
  font-size: 20rpx;
  padding: 4rpx 12rpx;
  border-radius: 6rpx;
}
.status.active {
  color: #67c23a;
  background: #f0f9eb;
}
.status.merged {
  color: #e6a23c;
  background: #fdf6ec;
}
.status.deleted {
  color: #999;
  background: #f0f0f0;
}
.content {
  margin-top: 12rpx;
  font-size: 26rpx;
  color: #666;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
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
.ops {
  display: flex;
  gap: 12rpx;
}
.op {
  background: #4caf50;
  color: #fff;
  margin: 0;
}
.op.del {
  background: #f56c6c;
}
.empty {
  text-align: center;
  color: #999;
  padding: 120rpx 0;
}
</style>
