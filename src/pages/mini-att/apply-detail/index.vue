<template>
  <view class="detail-page">
    <app-nav-bar theme="white" :title="pageTitle" />

    <!-- Tab 切换 -->
    <view class="detail-tabs">
      <view class="detail-tab" :class="{ active: tabIndex === 0 }" @tap="switchTab(0)">待审批</view>
      <view class="detail-tab" :class="{ active: tabIndex === 1 }" @tap="switchTab(1)">已处理</view>
    </view>

    <view class="detail-list">
      <view v-if="loading && page === 0" class="detail-empty">正在加载…</view>
      <view v-else-if="loadError && page === 0" class="detail-empty">
        <text>加载失败，请检查网络后重试</text>
        <view class="detail-retry" role="button" @tap="loadList()">重新加载</view>
      </view>
      <view v-else-if="list.length === 0 && !hasMore" class="detail-empty">暂无数据</view>
      <app-card v-for="item in list" :key="item.id" class="detail-item" padding="28rpx 24rpx" @click="onItemTap(item)">
        <view class="detail-item-top">
          <view class="detail-type-tag" :class="'tag-' + item.typeName">{{ item.typeLabel }}</view>
          <view class="detail-status" :class="item.status === 'pending' ? 'status-pending' : 'status-done'">{{ item.statusLabel || item.status }}</view>
        </view>
        <view class="detail-item-body">
          <view class="detail-item-row" v-for="(r, i) in buildRows(item)" :key="i">
            <text class="detail-label">{{ r.label }}</text>
            <text class="detail-value" :class="{ 'detail-reject': r.reject }">{{ r.value }}</text>
          </view>
        </view>
        <view class="detail-item-foot">
          <text class="detail-time">提交时间：{{ item.applyTime }}</text>
          <!-- 待审批且允许撤销时显示撤销按钮（文档 §4.12：POST apply/{id}/cancel） -->
          <view v-if="tabIndex === 0 && item.canCancel" class="detail-cancel-btn" @tap.stop="onCancelTap(item)">
            <text class="detail-cancel-text">撤销</text>
          </view>
        </view>
      </app-card>
      <view v-if="page > 0 && (hasMore || loadError)" class="detail-more" role="button" @tap="loadMore">
        {{ loading ? '正在加载…' : loadError ? '加载失败，点击重试' : '加载更多' }}
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getApplyList, cancelApply } from '@/api/attendance/apply'
import { getEmployeeId } from '@/utils/common'
import { buildApplyRows } from '@/utils/application'
import { useUserStore } from '@/stores/user'
import { createLatestRequest } from '@/utils/latest-request'
import { hideLoading, showLoading } from '@/composables/use-loading'

const userStore = useUserStore()
const employeeId = computed(() => getEmployeeId(userStore.id))

const pageTitle = ref('申请详情')
const typeName = ref('')
const tabIndex = ref(0)
const list = ref([])
const page = ref(0)
const hasMore = ref(false)
const loading = ref(false)
const loadError = ref(false)
const latestRequest = createLatestRequest()

onLoad((options) => {
  if (options && options.title) pageTitle.value = decodeURIComponent(options.title)
  if (options && options.type) typeName.value = options.type
  loadList()
})

function switchTab(idx) {
  tabIndex.value = idx
  loadList()
}

function buildRows(item) {
  return buildApplyRows(item)
}

function onItemTap(item) {
  if (item.id) {
    uni.navigateTo({ url: '/pages/mini-att/apply-detail-info/index?id=' + item.id })
  }
}

async function loadList(append = false) {
  if (append && (loading.value || !hasMore.value)) return
  const requestId = latestRequest.begin()
  const selectedTab = tabIndex.value
  const nextPage = append ? page.value + 1 : 1
  if (!append) {
    list.value = []
    page.value = 0
    hasMore.value = false
  }
  loading.value = true
  loadError.value = false
  const params = {
    employeeId: employeeId.value,
    scope: 'mine',
    page: nextPage,
    pageSize: 20
  }
  if (selectedTab === 0) params.status = 'pending'
  if (typeName.value) params.typeName = typeName.value
  try {
    const res = await getApplyList(params, true)
    if (!latestRequest.isCurrent(requestId)) return
    if (!res || res.code !== 200 || !res.data || !Array.isArray(res.data.list)) throw new Error('invalid list')
    const all = res.data.list
    const matches = all.filter(r => selectedTab === 0 ? r.status === 'pending' : r.status !== 'pending')
    list.value = append ? list.value.concat(matches) : matches
    page.value = nextPage
    const total = Number(res.data.total)
    hasMore.value = Number.isFinite(total) && res.data.total != null
      ? nextPage * params.pageSize < total && all.length > 0
      : all.length === params.pageSize
  } catch (error) {
    if (latestRequest.isCurrent(requestId)) loadError.value = true
  } finally {
    if (latestRequest.isCurrent(requestId)) loading.value = false
  }
}

function loadMore() {
  if (!loading.value) loadList(true)
}

function onCancelTap(item) {
  const id = item.id
  if (!id) return
  uni.showModal({
    title: '撤销申请',
    content: '确定撤销该申请吗？',
    confirmText: '撤销',
    confirmColor: '#FF5252',
    success: (res) => {
      if (!res.confirm) return
      showLoading({ title: '撤销中...' })
      cancelApply(id, { employeeId: employeeId.value, remark: '' }).then(r => {
        hideLoading()
        if (r && r.code === 200) {
          uni.showToast({ title: '已撤销', icon: 'success' })
          loadList()
        } else {
          uni.showToast({ title: (r && r.msg) || '撤销失败', icon: 'none' })
        }
      }).catch(() => {
        hideLoading()
      })
    }
  })
}
</script>

<style scoped>
.detail-page { min-height: 100vh; background: #F4F7FA; }
.detail-tabs { display: flex; background: #fff; border-radius: 24rpx 24rpx 0 0; box-shadow: 0 2rpx 12rpx rgba(17, 45, 78, 0.04); }
.detail-tab { flex: 1; text-align: center; font-size: 28rpx; color: #7A869A; padding: 26rpx 0; border-bottom: 4rpx solid transparent; }
.detail-tab.active { color: #0B63CE; font-weight: 700; border-bottom-color: #0B63CE; }
.detail-list { padding: 24rpx 24rpx 48rpx; }
.detail-empty { text-align: center; color: #B0B7C3; padding-top: 200rpx; font-size: 28rpx; }
/* 卡片外观由 app-card 提供，这里只控列表间距 */
.detail-item { margin-bottom: 24rpx; }
.detail-item-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20rpx; }
.detail-type-tag { font-size: 22rpx; padding: 6rpx 18rpx; border-radius: 8rpx; color: #fff; }
.tag-1 { background: #FF9800; }
.tag-2 { background: #0B63CE; }
.tag-3 { background: #FF5252; }
.tag-4 { background: #9C27B0; }
.tag-5 { background: #4CAF50; }
.tag-6 { background: #00ACC1; }   /* 调班（后端实际返回 typeName=6） */
.tag-7 { background: #8E24AA; }   /* 预留：调休 */
.tag-8 { background: #5C6BC0; }   /* 预留：公出 */
.detail-status { font-size: 22rpx; padding: 6rpx 18rpx; border-radius: 999rpx; }
.status-pending { background: #FFF3E0; color: #FF9800; }
.status-done { background: #E8F5E9; color: #22C55E; }
.detail-item-body { border-top: 1rpx solid #F2F4F7; padding-top: 20rpx; }
.detail-item-row { display: flex; margin-bottom: 14rpx; }
.detail-label { width: 150rpx; font-size: 25rpx; color: #9AA3AF; flex-shrink: 0; }
.detail-value { font-size: 25rpx; color: #1A1D28; flex: 1; }
.detail-reject { color: #FF5252; }
.detail-item-foot { border-top: 1rpx solid #F2F4F7; margin-top: 16rpx; padding-top: 18rpx; display: flex; align-items: center; justify-content: space-between; }
.detail-time { font-size: 22rpx; color: #B0B7C3; }
.detail-cancel-btn { background: #FFEBEE; border: none; border-radius: 999rpx; padding: 12rpx 32rpx; }
.detail-cancel-btn:active { opacity: 0.7; }
.detail-cancel-text { font-size: 24rpx; color: #FF5252; font-weight: 600; }

/* Light surface and readable secondary information. */
.detail-item { border: 1rpx solid #e5ebf2; border-radius: 16rpx; box-shadow: none; } .detail-empty { color: #657287; }

.detail-retry, .detail-more { color: #0B63CE; text-align: center; padding: 24rpx; font-size: 26rpx; }
.detail-value { min-width: 0; overflow-wrap: anywhere; word-break: break-word; }
.detail-item-foot { flex-wrap: wrap; gap: 16rpx; }
.detail-list, .detail-tabs { box-sizing: border-box; width: 100%; max-width: 720px; margin: 0 auto; }
@media (min-width: 600px) {
  .detail-tab { font-size: 14px; padding: 13px 0; border-bottom-width: 2px; }
  .detail-list { padding: 12px 12px 24px; }
  .detail-empty { padding-top: 100px; font-size: 14px; }
  .detail-item { margin-bottom: 12px; }
  .detail-item :deep(.app-card__body) { padding: 14px 12px !important; }
  .detail-item-top { margin-bottom: 10px; }
  .detail-type-tag, .detail-status { font-size: 11px; padding: 3px 9px; }
  .detail-item-body { padding-top: 10px; }
  .detail-item-row { margin-bottom: 7px; }
  .detail-label { width: 75px; font-size: 12.5px; }
  .detail-value { font-size: 12.5px; }
  .detail-item-foot { margin-top: 8px; padding-top: 9px; gap: 8px; }
  .detail-time { font-size: 11px; }
  .detail-cancel-btn { padding: 6px 16px; }
  .detail-cancel-text { font-size: 12px; }
  .detail-retry, .detail-more { padding: 12px; font-size: 13px; }
}
</style>
