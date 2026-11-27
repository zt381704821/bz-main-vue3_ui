<template>
  <view class="ga-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <!-- 页面标题 -->
    <view class="ga-head">
      <text class="ga-title">访客审批</text>
    </view>

    <!-- 选项卡：待审批（§14.1 approvalTasks）/ 已审批（§14.5 approvalRecords） -->
    <view class="ga-tabs">
      <view :class="tab === 'todo' ? 'ga-tab ga-tab--active' : 'ga-tab'" @tap="switchTab('todo')">
        待审批<text v-if="todoTotal > 0">（{{ todoTotal }}）</text>
      </view>
      <view :class="tab === 'done' ? 'ga-tab ga-tab--active' : 'ga-tab'" @tap="switchTab('done')">
        已审批
      </view>
    </view>

    <!-- 列表（文档 ApprovalTaskItem：预约审批 / 现场登记审批待办与已办） -->
    <view class="ga-list">
      <view class="ga-list-card" v-for="item in list" :key="item.taskId" @tap="onItemTap(item)">
        <view class="ga-card-head">
          <view class="ga-card-title-wrap">
            <text class="ga-card-title">{{ bizTypeLabel(item.businessType) }}</text>
            <text v-if="tab === 'done'" :class="'ga-status-tag ' + resultClass(item.approvalResult)">{{ resultLabel(item.approvalResult) }}</text>
          </view>
          <text class="ga-card-no">{{ bizNo(item) }}</text>
        </view>
        <text class="ga-line">申请时间：{{ shortTime(item.submitTime) }}</text>
        <text class="ga-line">访客：{{ item.visitorName }}</text>
        <text v-if="item.hostName" class="ga-line">被访人：{{ item.hostName }}</text>
        <text v-if="timeRow(item)" class="ga-line">{{ timeRow(item).label }}：{{ shortTime(timeRow(item).value) }}</text>
        <text v-if="tab === 'done' && (item.remark || item.finishTime)" class="ga-foot-status">
          <text v-if="item.remark">审批意见：{{ item.remark }}</text>
          <text v-if="item.finishTime">{{ item.remark ? ' · ' : '' }}办理时间：{{ shortTime(item.finishTime) }}</text>
        </text>
        <app-svg class="ga-card-arrow" name="chevron-right" size="28rpx" tone="muted" />
      </view>

      <view v-if="loading" class="ga-state">正在加载…</view>
      <view v-else-if="loadError" class="ga-state">
        <text>加载失败，请检查网络后重试</text>
        <view class="ga-retry" role="button" @tap="retryLoad">重新加载</view>
      </view>
      <view v-else-if="list.length === 0" class="ga-empty">
        <text>{{ tab === 'todo' ? '暂无待审批' : '暂无已审批记录' }}</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { createLatestRequest } from '@/utils/latest-request'
import { onLoad, onUnload, onReachBottom } from '@dcloudio/uni-app'
import { getApprovalTasks, getApprovalRecords, isStaff } from '@/api/visitor'

const tab = ref('todo')
const list = ref([])
const loading = ref(false)
const loadError = ref(false)
const latestRequest = createLatestRequest()
const page = ref(1)
const pageSize = 10
const lastPage = ref(false)
const todoTotal = ref(0)

function onHandled() {
  loadList(true)
}

onLoad(() => {
  if (!isStaff()) {
    uni.showToast({ title: '该页面仅员工账号可查看', icon: 'none' })
    setTimeout(() => uni.reLaunch({ url: '/pages/mini-vis/index' }), 800)
    return
  }
  uni.$on('approvalTaskHandled', onHandled)
  loadList(true)
})

onUnload(() => {
  uni.$off('approvalTaskHandled', onHandled)
})

onReachBottom(() => {
  if (!lastPage.value && !loading.value && !loadError.value) {
    loadList(false)
  }
})

function onItemTap(item) {
  if (tab.value !== 'todo') return
  uni.navigateTo({ url: '/pages/mini-vis/approval-task-detail/index?taskId=' + item.taskId })
}

function switchTab(t) {
  if (tab.value === t) return
  tab.value = t
  loadList(true)
}

async function loadList(reset) {
  if (!reset && loading.value) return
  const requestId = latestRequest.begin()
  const nextPage = reset ? 1 : page.value + 1
  loading.value = true
  loadError.value = false
  if (reset) { list.value = []; page.value = 0; lastPage.value = false }
  try {
    const params = { pageNum: nextPage, pageSize, businessType: 'ALL' }
    const api = tab.value === 'todo' ? getApprovalTasks : getApprovalRecords
    const res = await api(params)
    if (!latestRequest.isCurrent(requestId)) return
    if (!res || res.code !== 200 || !res.data || !Array.isArray(res.data.list)) throw new Error('Invalid list response')
    const arr = res.data.list
    list.value = reset ? arr : list.value.concat(arr)
    page.value = nextPage
    lastPage.value = arr.length < pageSize
    if (tab.value === 'todo' && reset) {
      const total = Number(res.data.total)
      todoTotal.value = Number.isFinite(total) && total > 0 ? total : arr.length
    }
  } catch (e) {
    if (latestRequest.isCurrent(requestId)) loadError.value = true
  } finally {
    if (latestRequest.isCurrent(requestId)) loading.value = false
  }
}

function retryLoad() {
  loadList(page.value === 0)
}

function bizNo(item) {
  return item.appointmentNo || item.registerNo || ''
}

function bizTypeLabel(t) {
  return String(t) === 'REGISTER' ? '现场登记审批' : '访客预约审批'
}

// 列表里的时间只显示到分钟
function shortTime(t) {
  const s = String(t || '')
  if (!s) return ''
  return s.replace(/(\d{2}:\d{2}):\d{2}$/, '$1')
}

function timeRow(item) {
  if (String(item.businessType) === 'REGISTER') {
    if (item.planEndTime) return { label: '计划离开', value: item.planEndTime }
    if (item.checkinTime) return { label: '签到时间', value: item.checkinTime }
    return null
  }
  if (item.visitStartTime || item.visitEndTime) {
    return { label: '访问时间', value: (item.visitStartTime || '') + ' ~ ' + (item.visitEndTime || '') }
  }
  return null
}

function resultLabel(r) {
  if (r === 'APPROVED') return '已通过'
  if (r === 'REJECTED') return '已驳回'
  return r || ''
}

function resultClass(r) {
  if (r === 'APPROVED') return 'ga-tag--pass'
  if (r === 'REJECTED') return 'ga-tag--reject'
  return 'ga-tag--todo'
}
</script>


<style scoped>
.ga-page { min-height: 100vh; background: #F4F7FA; }

/* ===== 页面标题 ===== */
.ga-head { padding: 16rpx 40rpx 4rpx; }
.ga-title {
  display: block;
  font-size: 48rpx;
  font-weight: 700;
  line-height: 1.35;
  letter-spacing: 1rpx;
  color: #1A1D28;
}

/* ===== Tab ===== */
.ga-tabs { display: flex; background: #fff; padding: 0 32rpx; position: sticky; top: 0; z-index: 5; }
.ga-tab { flex: 1; text-align: center; padding: 26rpx 0; font-size: 28rpx; color: #7A869A; position: relative; }
.ga-tab--active { color: #0B63CE; font-weight: 700; }
.ga-tab--active::after { content: ''; position: absolute; left: 50%; transform: translateX(-50%); bottom: 0; width: 56rpx; height: 6rpx; background: #0B63CE; border-radius: 3rpx; }

/* ===== 列表 ===== */
.ga-list { padding: 20rpx 32rpx 48rpx; box-sizing: border-box; }
.ga-list-card {
  position: relative;
  background: #fff;
  border: 1rpx solid #EEF1F6;
  border-radius: 16rpx;
  padding: 26rpx 60rpx 26rpx 26rpx;
  margin-bottom: 20rpx;
  transition: transform 0.15s;
}
.ga-list-card:active { transform: scale(0.99); }
.ga-card-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12rpx; }
.ga-card-title-wrap { display: flex; align-items: center; min-width: 0; }
.ga-card-title { font-size: 30rpx; font-weight: 700; color: #1A1D28; }
.ga-card-no { font-size: 22rpx; color: #9AA3AF; margin-left: 16rpx; }
.ga-line { display: block; margin-top: 8rpx; font-size: 25rpx; line-height: 1.5; color: #5A6577; overflow-wrap: anywhere; }
.ga-foot-status { display: block; margin-top: 12rpx; font-size: 23rpx; line-height: 1.5; color: #8A93A5; }
.ga-card-arrow { position: absolute; right: 18rpx; top: 50%; transform: translateY(-50%); }

.ga-status-tag { font-size: 22rpx; padding: 4rpx 14rpx; border-radius: 999rpx; flex-shrink: 0; }
.ga-tag--todo { color: #0B63CE; background: #EAF2FF; }
.ga-tag--pass { color: #22C55E; background: #E8F5E9; }
.ga-tag--reject { color: #FF5252; background: #FFEBEE; }

.ga-empty { text-align: center; color: #A9B3C4; padding-top: 180rpx; font-size: 26rpx; }
.ga-state { display: flex; flex-direction: column; align-items: center; gap: 16rpx; padding: 100rpx 24rpx; color: #657287; font-size: 26rpx; }
.ga-retry { color: #0b63ce; padding: 16rpx 24rpx; }

@media (min-width: 600px) {
  .ga-head { padding: 8px 20px 2px; }
  .ga-title { font-size: 24px; }
  .ga-tabs { padding: 0 16px; }
  .ga-tab { padding: 13px 0; font-size: 14px; }
  .ga-tab--active::after { width: 30px; height: 3px; border-radius: 2px; }
  .ga-list { padding: 10px 16px 24px; max-width: 720px; margin: 0 auto; }
  .ga-list-card { border-radius: 8px; padding: 13px 30px 13px 13px; margin-bottom: 10px; }
  .ga-card-head { margin-bottom: 6px; }
  .ga-card-title { font-size: 15px; }
  .ga-card-no { font-size: 11px; }
  .ga-line { margin-top: 4px; font-size: 12.5px; }
  .ga-foot-status { margin-top: 6px; font-size: 11.5px; }
  .ga-card-arrow { right: 9px; }
  .ga-card-arrow :deep(.app-svg) { width: 14px !important; height: 14px !important; }
  .ga-status-tag { font-size: 11px; padding: 2px 7px; }
  .ga-empty { padding-top: 90px; font-size: 13px; }
  .ga-state { gap: 8px; padding: 50px 12px; font-size: 13px; }
  .ga-retry { padding: 8px 12px; min-height: 44px; box-sizing: border-box; }
}
</style>
