<template>
  <view class="vr-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <!-- 页头：标题 + 搜索/筛选工具条 -->
    <view class="vr-head-bar">
      <view class="vr-head">
        <text class="vr-head-title">来访记录</text>
      </view>
      <view class="vr-toolbar">
        <view class="vr-search">
          <app-svg name="search" size="30rpx" tone="muted" />
          <input
            class="vr-search-input"
            type="text"
            v-model="keyword"
            placeholder="请输入访客姓名、企业名称"
            placeholder-class="vr-search-ph"
            confirm-type="search"
          />
          <view v-if="keyword" class="vr-search-clear" role="button" @tap="clearKeyword">
            <app-svg name="close" size="24rpx" tone="muted" />
          </view>
        </view>
        <view
          class="vr-filter-btn"
          :class="{ 'vr-filter-btn--on': !!filterStatus }"
          role="button"
          @tap="openFilter"
        >
          <app-svg name="filter" size="28rpx" :tone="filterStatus ? 'brand' : 'muted'" />
          <text class="vr-filter-text">{{ filterLabel }}</text>
        </view>
      </view>
    </view>

    <!-- 列表（文档 RegisterItem，员工作为被访人的登记记录） -->
    <view class="vr-list">
      <app-card
        class="vr-card"
        v-for="item in visibleList"
        :key="item.registerId"
        padding="0"
        @click="goDetail(item)"
      >
        <view class="vr-card-body">
          <view class="vr-card-main">
            <view class="vr-card-top">
              <view class="vr-avatar"><app-svg name="user" size="32rpx" /></view>
              <text class="vr-name">{{ item.visitorName || '访客' }}</text>
              <app-status-tag class="vr-status" domain="register" :value="item.registerStatus" />
            </view>
            <view v-if="item.companyName" class="vr-card-line">
              <app-svg name="briefcase" size="26rpx" tone="muted" />
              <text class="vr-line-text">{{ item.companyName }}</text>
            </view>
            <view v-if="metaText(item)" class="vr-card-line">
              <app-svg name="clipboard" size="26rpx" tone="muted" />
              <text class="vr-line-text vr-line-text--muted">{{ metaText(item) }}</text>
            </view>
            <view class="vr-times">
              <view class="vr-time-row">
                <app-svg name="pin" size="26rpx" tone="muted" />
                <text class="vr-time-text">签到：{{ item.checkinTime || '未签到' }}</text>
              </view>
              <view v-if="item.checkoutTime" class="vr-time-row">
                <app-svg name="swap" size="26rpx" tone="muted" />
                <text class="vr-time-text">签离：{{ item.checkoutTime }}</text>
              </view>
            </view>
          </view>
          <app-svg class="vr-card-arrow" name="chevron-right" size="28rpx" tone="muted" />
        </view>
      </app-card>

      <view v-if="loading" class="vr-state">正在加载…</view>
      <view v-else-if="loadError" class="vr-state">
        <text>加载失败，请检查网络后重试</text>
        <view class="vr-retry" role="button" @tap="retryLoad">重新加载</view>
      </view>
      <view v-else-if="visibleList.length === 0" class="vr-empty">
        <text>{{ emptyText }}</text>
        <view v-if="keyword || filterStatus" class="vr-reset" role="button" @tap="resetConditions">重置筛选</view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { createLatestRequest } from '@/utils/latest-request'
import { onLoad, onReachBottom } from '@dcloudio/uni-app'
import { getRegisters, isStaff } from '@/api/visitor'
import { visitorTypeLabel } from '@/utils/visitor'

const filters = [
  { label: '全部', value: '' },
  { label: '访问中', value: '2' },
  { label: '已签离', value: '3' }
]

const keyword = ref('')
const filterStatus = ref('')
const list = ref([])
const loading = ref(false)
const loadError = ref(false)
const latestRequest = createLatestRequest()
const page = ref(1)
const pageSize = 10
const lastPage = ref(false)

const filterLabel = computed(() => (filters.find((f) => f.value === filterStatus.value) || filters[0]).label)

// 接口只支持状态与时间范围，关键字在已加载数据内本地匹配
const visibleList = computed(() => {
  const kw = String(keyword.value || '').trim().toLowerCase()
  if (!kw) return list.value
  return list.value.filter((item) => {
    const name = String(item.visitorName || '').toLowerCase()
    const company = String(item.companyName || '').toLowerCase()
    return name.includes(kw) || company.includes(kw)
  })
})

const emptyText = computed(() => {
  if (keyword.value.trim() || filterStatus.value) {
    return lastPage.value ? '没有符合条件的来访记录' : '暂未找到匹配记录，可上拉加载更多'
  }
  return '暂无来访登记记录'
})

onLoad(() => {
  if (!isStaff()) {
    uni.showToast({ title: '该页面仅员工账号可查看', icon: 'none' })
    setTimeout(() => uni.reLaunch({ url: '/pages/mini-vis/index' }), 800)
    return
  }
  loadList(true)
})

onReachBottom(() => {
  if (!lastPage.value && !loading.value && !loadError.value) {
    loadList(false)
  }
})

function openFilter() {
  uni.showActionSheet({
    itemList: filters.map((f) => f.label),
    success: (res) => {
      const next = filters[res.tapIndex]
      if (!next || next.value === filterStatus.value) return
      onFilter(next.value)
    }
  })
}

function onFilter(v) {
  filterStatus.value = v
  loadList(true)
}

function clearKeyword() {
  keyword.value = ''
}

function resetConditions() {
  keyword.value = ''
  if (filterStatus.value) {
    filterStatus.value = ''
    loadList(true)
  }
}

function metaText(item) {
  const parts = []
  if (item.visitorType) parts.push(visitorTypeLabel(item.visitorType))
  if (item.hostName) {
    parts.push('被访人 ' + item.hostName + (item.hostDeptName ? '（' + item.hostDeptName + '）' : ''))
  }
  if (item.carNo) parts.push('车牌 ' + item.carNo)
  return parts.join(' · ')
}

async function loadList(reset) {
  if (!reset && loading.value) return
  const requestId = latestRequest.begin()
  const nextPage = reset ? 1 : page.value + 1
  loading.value = true
  loadError.value = false
  if (reset) { list.value = []; page.value = 0; lastPage.value = false }
  try {
    const params = { pageNum: nextPage, pageSize }
    if (filterStatus.value) params.registerStatus = filterStatus.value
    const res = await getRegisters(params)
    if (!latestRequest.isCurrent(requestId)) return
    if (!res || res.code !== 200 || !res.data || !Array.isArray(res.data.list)) throw new Error('Invalid list response')
    const arr = res.data.list
    list.value = reset ? arr : list.value.concat(arr)
    page.value = nextPage
    lastPage.value = arr.length < pageSize
  } catch (e) {
    if (latestRequest.isCurrent(requestId)) loadError.value = true
  } finally {
    if (latestRequest.isCurrent(requestId)) loading.value = false
  }
}

function retryLoad() {
  loadList(page.value === 0)
}

function goDetail(item) {
  uni.navigateTo({ url: '/pages/mini-vis/visit-record/detail?record=' + encodeURIComponent(JSON.stringify(item)) })
}
</script>


<style scoped>
.vr-page { min-height: 100vh; background: #F4F7FA; }

/* ===== 页头 ===== */
.vr-head-bar { background: #fff; padding-bottom: 20rpx; }
.vr-head { width: 100%; max-width: 720px; margin: 0 auto; padding: 16rpx 32rpx 8rpx; box-sizing: border-box; }
.vr-head-title { display: block; font-size: 48rpx; font-weight: 700; line-height: 1.35; letter-spacing: 1rpx; color: #1A1D28; text-align: left; }

/* ===== 搜索 + 筛选 ===== */
.vr-toolbar { display: flex; align-items: center; width: 100%; max-width: 720px; margin: 0 auto; padding: 8rpx 32rpx 0; box-sizing: border-box; }
.vr-search { flex: 1; min-width: 0; display: flex; align-items: center; height: 76rpx; padding: 0 24rpx; box-sizing: border-box; background: #F2F5F9; border-radius: 999rpx; }
.vr-search-input { flex: 1; min-width: 0; height: 76rpx; margin-left: 14rpx; font-size: 27rpx; color: #1A1D28; background: transparent; }
.vr-search-ph { color: #9AA6B6; font-size: 27rpx; }
.vr-search-clear { flex-shrink: 0; padding: 8rpx 0 8rpx 12rpx; }
.vr-filter-btn { flex-shrink: 0; display: flex; align-items: center; margin-left: 20rpx; padding: 8rpx 0 8rpx 8rpx; }
.vr-filter-text { margin-left: 8rpx; font-size: 27rpx; font-weight: 500; color: #596A7D; }
.vr-filter-btn--on .vr-filter-text { color: #0B63CE; font-weight: 700; }

/* ===== 列表 ===== */
.vr-list { box-sizing: border-box; max-width: 720px; margin: 0 auto; padding: 24rpx 24rpx 48rpx; }
/* 卡片外观由 app-card 提供，这里只控列表间距 */
.vr-card { margin-bottom: 24rpx; transition: transform 160ms ease-out; }
.vr-card:active { transform: scale(0.99); }
.vr-card-body { display: flex; align-items: center; padding: 28rpx 24rpx; box-sizing: border-box; }
.vr-card-main { flex: 1; min-width: 0; }

.vr-card-top { display: flex; align-items: center; }
.vr-avatar { flex-shrink: 0; width: 52rpx; height: 52rpx; margin-right: 14rpx; border-radius: 50%; background: #E6F0FD; display: flex; align-items: center; justify-content: center; }
.vr-name { flex: 1; min-width: 0; font-size: 32rpx; font-weight: 700; line-height: 1.3; color: #1A1D28; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
.vr-status { flex-shrink: 0; margin-left: 16rpx; }

.vr-card-line { display: flex; align-items: center; margin-top: 12rpx; padding-left: 4rpx; }
.vr-line-text { flex: 1; min-width: 0; margin-left: 10rpx; font-size: 26rpx; line-height: 1.45; color: #3D4655; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
.vr-line-text--muted { color: #7A869A; font-size: 25rpx; }

.vr-times { margin-top: 18rpx; padding-top: 18rpx; border-top: 1rpx solid #F2F4F7; }
.vr-time-row { display: flex; align-items: center; }
.vr-time-row + .vr-time-row { margin-top: 10rpx; }
.vr-time-text { flex: 1; min-width: 0; margin-left: 10rpx; font-size: 25rpx; line-height: 1.45; color: #596A7D; }

.vr-card-arrow { flex-shrink: 0; margin-left: 12rpx; }

.vr-empty { display: flex; flex-direction: column; align-items: center; gap: 24rpx; text-align: center; color: #657287; padding-top: 160rpx; font-size: 28rpx; }
.vr-reset { padding: 14rpx 40rpx; border: 1rpx solid #BCD5F3; border-radius: 999rpx; font-size: 26rpx; color: #0B63CE; background: #fff; }

/* Light surface and readable secondary information. */
.vr-card { border: 1rpx solid #e5ebf2; border-radius: 16rpx; box-shadow: none; }
.vr-state { display: flex; flex-direction: column; align-items: center; gap: 16rpx; padding: 100rpx 24rpx; color: #657287; font-size: 26rpx; }
.vr-retry { color: #0b63ce; padding: 16rpx 24rpx; }

@media (min-width: 600px) {
  .vr-head-bar { padding-bottom: 10px; }
  .vr-head { padding: 8px 16px 4px; }
  .vr-head-title { font-size: 24px; }
  .vr-toolbar { padding: 4px 16px 0; }
  .vr-search { height: 38px; padding: 0 12px; }
  .vr-search-input { height: 38px; margin-left: 7px; font-size: 13.5px; }
  .vr-search-ph { font-size: 13.5px; }
  .vr-filter-btn { margin-left: 10px; padding: 4px 0 4px 4px; }
  .vr-filter-text { margin-left: 4px; font-size: 13.5px; }
  .vr-filter-btn :deep(.app-svg) { width: 14px !important; height: 14px !important; }
  .vr-search :deep(.app-svg) { width: 15px !important; height: 15px !important; }

  .vr-list { padding: 12px 12px 24px; }
  .vr-card { margin-bottom: 12px; border-radius: 8px; }
  .vr-card-body { padding: 14px 12px; }
  .vr-avatar { width: 26px; height: 26px; margin-right: 7px; }
  .vr-avatar :deep(.app-svg) { width: 16px !important; height: 16px !important; }
  .vr-name { font-size: 16px; }
  .vr-status { margin-left: 8px; }
  .vr-card :deep(.app-status-tag) { padding: 3px 9px; font-size: 11px; }
  .vr-card-line { margin-top: 6px; }
  .vr-line-text { margin-left: 5px; font-size: 13px; }
  .vr-line-text--muted { font-size: 12.5px; }
  .vr-card-line :deep(.app-svg), .vr-time-row :deep(.app-svg) { width: 13px !important; height: 13px !important; }
  .vr-times { margin-top: 9px; padding-top: 9px; }
  .vr-time-row + .vr-time-row { margin-top: 5px; }
  .vr-time-text { margin-left: 5px; font-size: 12.5px; }
  .vr-card-arrow :deep(.app-svg), .vr-card-arrow { width: 14px !important; height: 14px !important; }
  .vr-empty { padding-top: 80px; font-size: 14px; }
  .vr-reset { padding: 7px 20px; font-size: 13px; }
  .vr-state { gap: 8px; padding: 50px 12px; font-size: 13px; }
  .vr-retry { min-height: 44px; box-sizing: border-box; padding: 8px 12px; }
}
</style>
