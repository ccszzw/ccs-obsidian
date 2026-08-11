<template>
  <view class="page">
    <view class="card">
      <view class="field">
        <text class="label">标题</text>
        <input class="input" v-model="title" placeholder="如:小区门口受伤的橘猫" maxlength="50" />
      </view>
      <view class="field">
        <text class="label">描述</text>
        <textarea
          class="textarea"
          v-model="content"
          placeholder="请描述动物特征、状态、发现位置等,便于 AI 比对是否重复上报"
          maxlength="500"
        ></textarea>
      </view>
    </view>

    <view class="card">
      <view class="field">
        <text class="label">位置</text>
        <view class="loc" @tap="chooseLocation">
          <text class="loc-text">{{ addressText || '自动定位或地图选点' }}</text>
          <text class="loc-icon">定位 ›</text>
        </view>
      </view>
    </view>

    <view class="card">
      <view class="field">
        <text class="label">图片/视频</text>
        <view class="media-grid">
          <view v-for="(m, i) in media" :key="i" class="media-item">
            <image v-if="m.media_type === 'image'" class="media-img" :src="m.filePath" mode="aspectFill" />
            <view v-else class="media-video" @tap="previewVideo(i)">▶ 视频</view>
            <view class="media-del" @tap.stop="removeMedia(i)">×</view>
          </view>
          <view class="media-add" @tap="chooseMedia">
            <text class="add-plus">+</text>
            <text class="add-text">添加</text>
          </view>
        </view>
      </view>
    </view>

    <button class="submit" :loading="submitting" :disabled="submitting" @tap="submit">发布留言</button>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { createMessage, fetchDuplicates } from '../../api/message.js'
import { uploadFile } from '../../api/request.js'
import { requireLogin } from '../../utils/auth.js'

const title = ref('')
const content = ref('')
const addressText = ref('')
const location = ref(null)
const media = ref([])
const submitting = ref(false)
const clientMsgId = ref(genClientMsgId())

function genClientMsgId() {
  return 'm-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10)
}

onShow(() => {
  requireLogin()
})

function chooseMedia() {
  uni.showActionSheet({
    itemList: ['拍照/相册', '选择视频'],
    success: (res) => {
      if (res.tapIndex === 0) {
        uni.chooseImage({
          count: 3 - media.value.filter((m) => m.media_type === 'image').length,
          success: (r) => {
            r.tempFilePaths.forEach((p) => media.value.push({ filePath: p, media_type: 'image' }))
          }
        })
      } else {
        uni.chooseVideo({
          sourceType: ['album', 'camera'],
          success: (r) => {
            media.value = media.value.filter((m) => m.media_type !== 'video')
            media.value.push({ filePath: r.tempFilePath, media_type: 'video' })
          }
        })
      }
    }
  })
}

function removeMedia(i) {
  media.value.splice(i, 1)
}

function previewVideo() {
  uni.showToast({ title: '请通过详情页查看', icon: 'none' })
}

function chooseLocation() {
  uni.chooseLocation({
    success: (res) => {
      location.value = { latitude: res.latitude, longitude: res.longitude }
      addressText.value = res.address || res.name
    },
    fail: (err) => {
      if (err.errMsg.includes('auth')) {
        uni.showToast({ title: '请在设置中允许定位权限', icon: 'none' })
      }
    }
  })
}

async function submit() {
  if (!title.value.trim()) return uni.showToast({ title: '请填写标题', icon: 'none' })
  if (!requireLogin()) return
  submitting.value = true
  try {
    let loc = location.value
    if (!loc) {
      loc = await new Promise((resolve) => {
        uni.getLocation({
          type: 'gcj02',
          success: (r) => resolve({ latitude: r.latitude, longitude: r.longitude }),
          fail: () => resolve(null)
        })
      })
    }
    if (!loc) return uni.showToast({ title: '请先选择位置', icon: 'none' })

    const uploaded = []
    for (const m of media.value) {
      uni.showLoading({ title: `上传中 ${uploaded.length + 1}/${media.value.length}` })
      const res = await uploadFile(m.filePath)
      uploaded.push({ media_type: res.media_type, url: res.url })
    }
    uni.hideLoading()

    const data = await createMessage({
      title: title.value.trim(),
      content: content.value.trim(),
      longitude: loc.longitude,
      latitude: loc.latitude,
      address_text: addressText.value,
      media: uploaded,
      client_msg_id: clientMsgId.value
    })

    // 发布成功后更换幂等键,避免下次发布被误判为重复
    clientMsgId.value = genClientMsgId()

    // 轮询 AI 重复检测结果
    const dups = await fetchDuplicates(data.id)
    const msg = dups.items && dups.items.length > 0
      ? `AI 检测发现 ${dups.items.length} 条相似留言,可能重复上报`
      : '发布成功'

    uni.showModal({
      title: msg === '发布成功' ? '发布成功' : 'AI 重复提示',
      content: msg,
      showCancel: false,
      success: () => uni.switchTab({ url: '/pages/index/index' })
    })
  } catch (e) {
    uni.hideLoading()
    uni.showToast({ title: '发布失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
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
.field {
  margin-bottom: 20rpx;
}
.label {
  display: block;
  font-size: 28rpx;
  font-weight: 600;
  margin-bottom: 12rpx;
}
.input {
  font-size: 28rpx;
  padding: 16rpx;
  background: #f7f7f7;
  border-radius: 8rpx;
}
.textarea {
  width: 100%;
  height: 180rpx;
  box-sizing: border-box;
  font-size: 28rpx;
  padding: 16rpx;
  background: #f7f7f7;
  border-radius: 8rpx;
}
.loc {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16rpx;
  background: #f7f7f7;
  border-radius: 8rpx;
}
.loc-text {
  flex: 1;
  font-size: 26rpx;
  color: #666;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.loc-icon {
  font-size: 24rpx;
  color: #4caf50;
}
.media-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}
.media-item {
  position: relative;
  width: 160rpx;
  height: 160rpx;
}
.media-img,
.media-video {
  width: 100%;
  height: 100%;
  border-radius: 8rpx;
  background: #eee;
  display: flex;
  align-items: center;
  justify-content: center;
}
.media-del {
  position: absolute;
  top: -12rpx;
  right: -12rpx;
  width: 36rpx;
  height: 36rpx;
  line-height: 32rpx;
  text-align: center;
  background: rgba(0, 0, 0, 0.6);
  color: #fff;
  border-radius: 50%;
}
.media-add {
  width: 160rpx;
  height: 160rpx;
  border: 2rpx dashed #ccc;
  border-radius: 8rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #999;
}
.add-plus {
  font-size: 48rpx;
  line-height: 1;
}
.add-text {
  font-size: 22rpx;
  margin-top: 8rpx;
}
.submit {
  background: #4caf50;
  color: #fff;
  border-radius: 44rpx;
  margin-top: 20rpx;
  font-size: 30rpx;
}
.submit[disabled] {
  opacity: 0.6;
}
</style>
