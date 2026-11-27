<template>
  <view class="myapply-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <!-- 页面标题：与发起申请/我的考勤一致 -->
    <view class="myapply-head">
      <text class="myapply-head-title">我的申请</text>
    </view>

    <view class="myapply-body">
      <view class="myapply-section-title">申请记录</view>

      <view v-if="loading" class="myapply-state">正在加载申请类型…</view>
      <view v-else-if="loadFailed" class="myapply-state">
        <text>申请类型加载失败，请检查网络后重试</text>
        <view class="myapply-retry" role="button" @tap="loadApplyTypes">重新加载</view>
      </view>
      <view v-else class="myapply-grid">
        <view
          v-for="(item, i) in applyList"
          :key="i"
          class="myapply-cell"
          @tap="onApplyTap(item)"
        >
          <view class="myapply-icon">
            <app-svg :name="item.icon || 'clipboard'" size="40rpx" />
          </view>
          <text class="myapply-cell-name">{{ item.applicationTypeLabel || item.name }}</text>
          <app-svg name="chevron-right" size="28rpx" tone="muted" />
        </view>
        <view v-if="applyList.length === 0 && !loading" class="myapply-empty">暂无申请类型</view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad, onShow, onHide, onUnload } from '@dcloudio/uni-app'
import { getApplyTypes } from '@/api/attendance/apply'
import { getEmployeeId } from '@/utils/common'
import { useUserStore } from '@/stores/user'
import { applicationVisual } from '@/utils/application-visuals'

const userStore = useUserStore()
const employeeId = computed(() => getEmployeeId(userStore.id))

const loading = ref(false)
const loadFailed = ref(false)
const applyList = ref([])
const jumpLock = ref(false)
let fromChild = false
let pendingChild = false
let unlockTimer = null

onLoad(() => {
  loadApplyTypes()
})

onShow(() => {
  if (fromChild) {
    fromChild = false
    jumpLock.value = true
    clearTimeout(unlockTimer)
    unlockTimer = setTimeout(() => {
      jumpLock.value = false
    }, 400)
  }
})

onHide(() => {
  if (pendingChild) {
    fromChild = true
    pendingChild = false
  }
})

onUnload(() => {
  clearTimeout(unlockTimer)
})

async function loadApplyTypes() {
  if (loading.value) return
  loading.value = true
  loadFailed.value = false
  try {
    const res = await getApplyTypes({ employeeId: employeeId.value })
    if (!res || res.code !== 200 || !res.data || !Array.isArray(res.data.list)) {
      throw new Error('申请类型数据不可用')
    }
    applyList.value = res.data.list.map((item, i) => Object.assign({}, item, applicationVisual(item, i)))
  } catch (error) {
    applyList.value = []
    loadFailed.value = true
  } finally {
    loading.value = false
  }
}

function onApplyTap(item) {
  if (jumpLock.value) {
    return
  }
  pendingChild = true
  const title = item.applicationTypeLabel || item.name || ''
  let typeName = item.typeName || ''
  if (!typeName && item.applicationType) {
    typeName = mapApplicationType(item.applicationType)
  }
  let url = '/pages/mini-att/apply-detail/index?title=' + encodeURIComponent(title)
  if (typeName) {
    url += '&type=' + encodeURIComponent(typeName)
  }
  uni.navigateTo({ url: url })
}

function mapApplicationType(at) {
  const map = {
    'leave': '2',
    'supplement': '1',
    'business_trip': '4',
    'overtime': '3',
    'outside': '5'
  }
  return map[at] || ''
}
</script>

<style scoped>
.myapply-page { min-height: 100vh; background: #F4F7FA; }

/* ===== 页面标题 ===== */
.myapply-head { padding: 16rpx 40rpx 6rpx; }
.myapply-head-title { display: block; text-align: center; font-size: 48rpx; font-weight: 700; line-height: 1.35; letter-spacing: 1rpx; color: #1A1D28; }

.myapply-body { padding: 24rpx 32rpx 48rpx; }
.myapply-section-title { margin: 8rpx 4rpx 20rpx; font-size: 30rpx; font-weight: 700; line-height: 1.4; color: #1A1D28; }

.myapply-grid { display: flex; flex-direction: column; gap: 12rpx; }
.myapply-cell { display: flex; align-items: center; width: 100%; padding: 20rpx; box-sizing: border-box; background: #fff; border: 1rpx solid #EFF2F7; border-radius: 16rpx; transition: transform 0.15s; }
.myapply-cell:active { transform: scale(0.98); }
/* 图标底色由数据 item.bg 决定（缺省 #0B63CE），此处不覆盖 background */
.myapply-icon { width: 72rpx; height: 72rpx; margin-right: 20rpx; border-radius: 50%; background: #E6F0FD; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.myapply-cell-name { flex: 1; font-size: 28rpx; color: #1A1D28; font-weight: 500; }
.myapply-empty { width: 100%; text-align: center; color: #B0B7C3; padding: 80rpx 0; font-size: 28rpx; }

.myapply-state { padding: 70rpx 20rpx; text-align: center; color: #596a7d; font-size: 27rpx; line-height: 1.6; }
.myapply-retry { display: flex; align-items: center; justify-content: center; min-height: 88rpx; margin: 24rpx auto 0; max-width: 240rpx; border: 1rpx solid #bcd5f3; border-radius: 12rpx; color: #0b63ce; background: #fff; }

@media (min-width: 600px) {
  .myapply-head { padding: 8px 20px 3px; }
  .myapply-head-title { font-size: 24px; }
  .myapply-body { box-sizing: border-box; max-width: 720px; margin: 0 auto; padding: 12px 16px 24px; }
  .myapply-section-title { margin: 4px 2px 10px; font-size: 15px; }
  .myapply-grid { gap: 6px; }
  .myapply-cell { padding: 10px; border-radius: 8px; }
  .myapply-icon { width: 36px; height: 36px; margin-right: 10px; }
  .myapply-icon :deep(.app-svg) { width: 20px !important; height: 20px !important; }
  .myapply-cell-name { font-size: 14px; }
  .myapply-empty, .myapply-state { padding: 35px 10px; font-size: 13.5px; }
  .myapply-retry { min-height: 44px; max-width: 120px; margin-top: 12px; border-radius: 6px; }
}
</style>
