<template>
  <view class="page">
    <map
      class="map"
      :latitude="center.lat"
      :longitude="center.lng"
      :markers="markers"
      :scale="13"
      show-location
      @markertap="onMarkerTap"
    ></map>

    <view class="list">
      <view class="list-title">
        <text>附近救助留言</text>
        <text class="list-tip" v-if="loading">加载中...</text>
      </view>
      <view v-for="m in items" :key="m.id" class="card" @tap="goDetail(m.id)">
        <view class="card-head">
          <text class="card-title">{{ m.title }}</text>
          <text class="badge" v-if="m.ai_dup_status === 'pending'">AI 待审核</text>
          <text class="badge dup" v-else-if="m.ai_dup_status === 'duplicate'">重复</text>
        </view>
        <view class="card-content">{{ m.content || '暂无描述' }}</view>
        <view class="card-media" v-if="m.media && m.media.length">
          <image
            v-for="(img, i) in m.media.filter(x => x.media_type === 'image')"
            :key="i"
            class="thumb"
            :src="img.url"
            mode="aspectFill"
          ></image>
        </view>
        <view class="card-meta">
          <text class="meta-item" v-if="m.distance != null">{{ formatDistance(m.distance) }}</text>
          <text class="meta-item">{{ formatTime(m.created_at) }}</text>
        </view>
      </view>
      <view v-if="!loading && items.length === 0" class="empty">附近还没有救助留言</view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { fetchMessages } from '../../api/message.js'
import { ensureLogin } from '../../utils/auth.js'
import { formatTime, formatDistance } from '../../utils/auth.js'

const center = ref({ lat: 39.9042, lng: 116.4074 })
const items = ref([])
const loading = ref(false)

const markers = computed(() =>
  items.value.map((m) => ({
    id: m.id,
    latitude: m.latitude,
    longitude: m.longitude,
    width: 28,
    height: 36,
    callout: {
      content: m.title,
      display: 'BYCLICK',
      borderRadius: 4,
      padding: 6,
      fontSize: 12,
      color: '#333333',
      bgColor: '#ffffff'
    }
  }))
)

function load(lat, lng) {
  loading.value = true
  fetchMessages({ lat, lng, radius: 10000, page_size: 50 })
    .then((data) => {
      items.value = data.items || []
    })
    .finally(() => {
      loading.value = false
    })
}

function locate() {
  uni.getLocation({
    type: 'gcj02',
    success: (res) => {
      center.value = { lat: res.latitude, lng: res.longitude }
      load(res.latitude, res.longitude)
    },
    fail: () => {
      uni.showToast({ title: '获取定位失败', icon: 'none' })
      load()
    }
  })
}

function onMarkerTap(e) {
  goDetail(e.detail.markerId)
}

function goDetail(id) {
  uni.navigateTo({ url: `/pages/detail/detail?id=${id}` })
}

onShow(() => {
  ensureLogin().then(locate)
})
</script>

<style scoped lang="scss">
.page {
  display: flex;
  flex-direction: column;
}
.map {
  width: 100%;
  height: 40vh;
}
.list {
  flex: 1;
  padding: 20rpx;
  box-sizing: border-box;
}
.list-title {
  font-size: 30rpx;
  font-weight: 600;
  margin-bottom: 16rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.list-tip {
  font-size: 24rpx;
  color: #999;
  font-weight: normal;
}
.card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.04);
}
.card-head {
  display: flex;
  align-items: center;
}
.card-title {
  font-size: 32rpx;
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
.card-content {
  margin-top: 12rpx;
  font-size: 26rpx;
  color: #666;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.card-media {
  display: flex;
  gap: 12rpx;
  margin-top: 12rpx;
  overflow: hidden;
}
.thumb {
  width: 160rpx;
  height: 160rpx;
  border-radius: 8rpx;
  flex-shrink: 0;
}
.card-meta {
  display: flex;
  gap: 20rpx;
  margin-top: 12rpx;
  font-size: 22rpx;
  color: #999;
}
.empty {
  text-align: center;
  color: #999;
  padding: 80rpx 0;
}
</style>
