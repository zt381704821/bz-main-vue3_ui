<template>
  <view class="vrd-page">
    <app-nav-bar theme="white" title="登记详情" />

    <view v-if="loaded && !validRecord" class="vrd-empty">登记信息不可用，请返回列表重新选择</view>
    <view v-else-if="loaded" class="vrd-scroll">
      <!-- 登记信息 -->
      <view class="vrd-card">
        <view class="vrd-title">登记信息</view>
        <view class="vrd-card-head">
          <text class="vrd-no">{{ detail.registerNo }}</text>
          <app-status-tag domain="register" :value="detail.registerStatus" />
        </view>
        <view class="vrd-row"><text class="vrd-label">登记来源</text><text class="vrd-value">{{ registerSourceLabel(detail.registerSource) }}</text></view>
        <view class="vrd-row" v-if="detail.checkinTime"><text class="vrd-label">签到时间</text><text class="vrd-value">{{ detail.checkinTime }}</text></view>
        <view class="vrd-row" v-if="detail.checkoutTime"><text class="vrd-label">签离时间</text><text class="vrd-value">{{ detail.checkoutTime }}</text></view>
        <view class="vrd-row" v-if="detail.appointmentId"><text class="vrd-label">关联预约</text><text class="vrd-value">{{ detail.appointmentId }}</text></view>
      </view>

      <!-- 访客信息 -->
      <view class="vrd-card">
        <view class="vrd-title">访客信息</view>
        <view class="vrd-row"><text class="vrd-label">姓名</text><text class="vrd-value">{{ detail.visitorName }}</text></view>
        <view class="vrd-row" v-if="detail.visitorType"><text class="vrd-label">类型</text><text class="vrd-value">{{ visitorTypeLabel(detail.visitorType) }}</text></view>
        <view class="vrd-row" v-if="detail.phone"><text class="vrd-label">手机号</text><text class="vrd-value">{{ detail.phone }}</text></view>
        <view class="vrd-row" v-if="detail.companyName"><text class="vrd-label">企业名称</text><text class="vrd-value">{{ detail.companyName }}</text></view>
        <view class="vrd-row" v-if="detail.carNo"><text class="vrd-label">车牌号</text><text class="vrd-value">{{ detail.carNo }}</text></view>
        <view class="vrd-row" v-if="detail.photoUrl">
          <text class="vrd-label">照片</text>
          <image
            v-if="!photoFailed"
            class="vrd-photo"
            :src="photoSrc"
            mode="aspectFill"
            @tap="onPreviewPhoto"
            @error="photoFailed = true"
          ></image>
          <text v-else class="vrd-value vrd-photo-fail">照片加载失败</text>
        </view>
      </view>

      <!-- 被访人 / 区域 -->
      <view class="vrd-card">
        <view class="vrd-title">被访人与区域</view>
        <view class="vrd-row"><text class="vrd-label">被访人</text><text class="vrd-value">{{ detail.hostName }}</text></view>
        <view class="vrd-row" v-if="detail.hostDeptName"><text class="vrd-label">部门</text><text class="vrd-value">{{ detail.hostDeptName }}</text></view>
        <view class="vrd-row" v-if="detail.regions && detail.regions.length">
          <text class="vrd-label">区域</text>
          <text class="vrd-value">{{ detail.regions.map(r => r.regionName).join('、') }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import config from '@/config'
import { registerSourceLabel, visitorTypeLabel } from '@/utils/visitor'

const detail = ref({})
const loaded = ref(false)
const validRecord = ref(false)
const photoFailed = ref(false)

const photoSrc = computed(() => {
  return fullUrl(detail.value && detail.value.photoUrl)
})

onLoad((options) => {
  let record = null
  try { record = JSON.parse(decodeURIComponent(options.record || '{}')) } catch (e) { record = {} }
  validRecord.value = !!record && typeof record === 'object' && !Array.isArray(record) && record.registerId !== undefined && record.registerId !== null && record.registerId !== ''
  detail.value = validRecord.value ? record : {}
  loaded.value = true
})

function fullUrl(u) {
  const s = String(u || '').trim()
  if (!s) return ''
  if (/^(https?:)?\/\//i.test(s) || /^data:/i.test(s)) return s
  return config.baseUrl.replace(/\/+$/, '') + (s.charAt(0) === '/' ? s : '/' + s)
}

function onPreviewPhoto() {
  if (!photoSrc.value) return
  uni.previewImage({ urls: [photoSrc.value], current: photoSrc.value })
}
</script>


<style scoped>
.vrd-page { min-height: 100vh; background: #F4F7FA; }


.vrd-scroll { box-sizing: border-box; width: 100%; max-width: 720px; margin: 0 auto; padding: 24rpx 24rpx 48rpx; }
.vrd-card { background: #fff; border-radius: 24rpx; padding: 28rpx 24rpx; margin-bottom: 24rpx; box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.06); }
.vrd-title { font-size: 30rpx; font-weight: 700; color: #1A1D28; margin-bottom: 20rpx; display: flex; align-items: center; }
.vrd-title::before { content: ''; width: 8rpx; height: 30rpx; background: linear-gradient(180deg, #0B63CE, #4DA8E5); border-radius: 4rpx; margin-right: 14rpx; }
.vrd-card-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20rpx; }
.vrd-no { font-size: 26rpx; color: #9AA3AF; }
.vrd-row { display: flex; align-items: flex-start; margin-bottom: 16rpx; }
.vrd-label { width: 170rpx; font-size: 25rpx; color: #9AA3AF; flex-shrink: 0; }
.vrd-value { font-size: 25rpx; color: #1A1D28; flex: 1; min-width: 0; overflow-wrap: anywhere; word-break: break-word; }
.vrd-photo { width: 120rpx; height: 120rpx; border-radius: 16rpx; background: #F0F3F8; }
.vrd-photo-fail { color: #B0B7C3; font-size: 24rpx; }


/* Light surface and readable secondary information. */
.vrd-card { border: 1rpx solid #e5ebf2; border-radius: 16rpx; box-shadow: none; } .vrd-label { color: #596a7d; }

.vrd-empty { padding: 100rpx 32rpx; text-align: center; color: #596a7d; font-size: 28rpx; line-height: 1.6; }
@media (min-width: 600px) and (max-width: 1023px) {
  .vrd-scroll { padding: 12px 12px 24px; }
  .vrd-card { border-radius: 8px; padding: 14px 12px; margin-bottom: 12px; }
  .vrd-card :deep(.app-status-tag) { padding: 3px 9px; font-size: 11px; }
  .vrd-title { font-size: 15px; margin-bottom: 10px; }
  .vrd-title::before { width: 4px; height: 15px; border-radius: 2px; margin-right: 7px; }
  .vrd-card-head { margin-bottom: 10px; }
  .vrd-no { font-size: 13px; }
  .vrd-row { margin-bottom: 8px; }
  .vrd-label { width: 85px; font-size: 12.5px; }
  .vrd-value { font-size: 12.5px; }
  .vrd-photo { width: 60px; height: 60px; border-radius: 8px; }
  .vrd-photo-fail { font-size: 12px; }
  .vrd-empty { padding: 50px 16px; font-size: 14px; }
}
</style>
