<template>
  <view class="approval-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <!-- 页面标题：与发起申请/我的申请一致 -->
    <view class="approval-head">
      <text class="approval-head-title">我的审批</text>
    </view>

    <!-- Tab 切换 -->
    <view class="approval-tabs">
      <view class="approval-tab" :class="{ active: tabIndex === 0 }" @tap="switchTab(0)">
        <text class="approval-tab-text">待审批</text>
      </view>
      <view class="approval-tab" :class="{ active: tabIndex === 1 }" @tap="switchTab(1)">
        <text class="approval-tab-text">已处理</text>
      </view>
    </view>

    <!-- 列表 -->
    <view class="approval-list">
      <view v-if="loading && page === 0" class="approval-empty">正在加载…</view>
      <view v-else-if="loadError && page === 0" class="approval-empty">
        <text>加载失败，请检查网络后重试</text>
        <view class="approval-retry" role="button" @tap="loadList()">重新加载</view>
      </view>
      <view v-else-if="list.length === 0 && !hasMore" class="approval-empty">暂无数据</view>
      <app-card v-for="item in list" :key="item.id" class="approval-item" padding="28rpx 24rpx">
        <view class="approval-item-top">
          <view class="approval-type-tag" :class="'tag-' + item.typeName">{{ item.typeLabel }}</view>
          <view class="approval-status" :class="item.status === 'pending' ? 'status-pending' : 'status-done'">{{ item.statusLabel || item.status }}</view>
        </view>
        <view class="approval-item-body">
          <view class="approval-item-row">
            <text class="approval-label">开始时间</text>
            <text class="approval-value">{{ item.startTime }}</text>
          </view>
          <view class="approval-item-row" v-if="item.endTime">
            <text class="approval-label">结束时间</text>
            <text class="approval-value">{{ item.endTime }}</text>
          </view>
          <view class="approval-item-row" v-if="item.remark">
            <text class="approval-label">备注</text>
            <text class="approval-value">{{ item.remark }}</text>
          </view>
          <view class="approval-item-row" v-if="item.employeeName">
            <text class="approval-label">申请人</text>
            <text class="approval-value">{{ item.employeeName }}（{{ item.pin }}）</text>
          </view>
          <view class="approval-item-row" v-if="item.rejectReason">
            <text class="approval-label">拒绝原因</text>
            <text class="approval-value approval-reject">{{ item.rejectReason }}</text>
          </view>
        </view>
        <view class="approval-item-foot">
          <text class="approval-time">提交时间：{{ item.applyTime }}</text>
          <view v-if="item.status === 'pending' && item.canApprove" class="approval-actions">
            <view class="approval-btn reject" @tap="onReject(item)">驳回</view>
            <view class="approval-btn pass" @tap="onPass(item)">通过</view>
          </view>
        </view>
      </app-card>
      <view v-if="page > 0 && (hasMore || loadError)" class="approval-more" role="button" @tap="loadMore">
        {{ loading ? '正在加载…' : loadError ? '加载失败，点击重试' : '加载更多' }}
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getApplyList } from '@/api/attendance/apply'
import { getEmployeeId } from '@/utils/common'
import { useUserStore } from '@/stores/user'
import { createLatestRequest } from '@/utils/latest-request'
import { useAttendanceApproval } from '@/composables/use-attendance-approval'

const userStore = useUserStore()
const employeeId = computed(() => getEmployeeId(userStore.id))

const tabIndex = ref(0)
const list = ref([])
const page = ref(0)
const hasMore = ref(false)
const loading = ref(false)
const loadError = ref(false)
const latestRequest = createLatestRequest()

onLoad(() => {
  loadList()
})

function switchTab(idx) {
  tabIndex.value = idx
  loadList()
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
    scope: 'approve',
    page: nextPage,
    pageSize: 20
  }
  if (selectedTab === 0) params.status = 'pending'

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

const {
  promptApprove: onPass,
  promptReject: onReject
} = useAttendanceApproval({
  employeeId,
  onSuccess: () => loadList()
})
</script>

<style scoped>
.approval-page { min-height: 100vh; background: #F4F7FA; }

/* ===== 页面标题 ===== */
.approval-head { padding: 16rpx 40rpx 6rpx; }
.approval-head-title { display: block; text-align: center; font-size: 48rpx; font-weight: 700; line-height: 1.35; letter-spacing: 1rpx; color: #1A1D28; }

/* ===== Tab ===== */
.approval-tabs { display: flex; background: #fff; padding: 0 40rpx; border-bottom: 1rpx solid #F2F4F7; }
.approval-tab { flex: 1; text-align: center; padding: 24rpx 0; position: relative; }
.approval-tab-text { font-size: 28rpx; color: #7A869A; }
.approval-tab.active .approval-tab-text { color: #0B63CE; font-weight: 700; }
.approval-tab.active::after { content: ''; position: absolute; bottom: 0; left: 50%; transform: translateX(-50%); width: 60rpx; height: 6rpx; background: #0B63CE; border-radius: 3rpx; }
.approval-list { padding: 24rpx 24rpx 48rpx; }
.approval-empty { text-align: center; color: #B0B7C3; padding-top: 200rpx; font-size: 28rpx; }
/* 卡片外观由 app-card 提供，这里只控列表间距 */
.approval-item { margin-bottom: 24rpx; }
.approval-item-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20rpx; }
.approval-type-tag { font-size: 22rpx; padding: 6rpx 18rpx; border-radius: 8rpx; color: #fff; }
.tag-1 { background: #FF9800; }
.tag-2 { background: #0B63CE; }
.tag-3 { background: #FF5252; }
.tag-4 { background: #9C27B0; }
.tag-5 { background: #4CAF50; }
.approval-status { font-size: 22rpx; padding: 6rpx 18rpx; border-radius: 999rpx; }
.status-pending { background: #FFF3E0; color: #FF9800; }
.status-done { background: #E8F5E9; color: #22C55E; }
.approval-item-body { border-top: 1rpx solid #F2F4F7; padding-top: 20rpx; }
.approval-item-row { display: flex; margin-bottom: 14rpx; }
.approval-label { width: 150rpx; font-size: 25rpx; color: #9AA3AF; flex-shrink: 0; }
.approval-value { font-size: 25rpx; color: #1A1D28; flex: 1; }
.approval-reject { color: #FF5252; }
.approval-item-foot { border-top: 1rpx solid #F2F4F7; margin-top: 16rpx; padding-top: 18rpx; display: flex; justify-content: space-between; align-items: center; }
.approval-time { font-size: 22rpx; color: #B0B7C3; }
.approval-actions { display: flex; gap: 16rpx; }
.approval-btn { font-size: 24rpx; padding: 12rpx 32rpx; border-radius: 999rpx; font-weight: 600; }
.approval-btn:active { opacity: 0.75; }
.approval-btn.reject { background: #FFEBEE; color: #FF5252; }
.approval-btn.pass { background: #E8F5E9; color: #22C55E; }

/* 实体白卡 + 极轻描边 */
.approval-item { border: 1rpx solid #EFF2F7; border-radius: 20rpx; box-shadow: none; }
.approval-empty { color: #657287; }

.approval-retry, .approval-more { color: #0B63CE; text-align: center; padding: 24rpx; font-size: 26rpx; }
.approval-value { min-width: 0; overflow-wrap: anywhere; word-break: break-word; }
.approval-item-foot { flex-wrap: wrap; gap: 16rpx; }
.approval-list, .approval-tabs { box-sizing: border-box; width: 100%; max-width: 720px; margin: 0 auto; }
@media (min-width: 600px) {
  .approval-head { padding: 8px 20px 3px; }
  .approval-head-title { font-size: 24px; }
  .approval-tabs { padding: 0 20px; }
  .approval-tab { padding: 12px 0; }
  .approval-tab-text { font-size: 14px; }
  .approval-tab.active::after { width: 30px; height: 3px; }
  .approval-list { padding: 12px 12px 24px; }
  .approval-empty { padding-top: 100px; font-size: 14px; }
  .approval-item { margin-bottom: 12px; }
  .approval-item :deep(.app-card__body) { padding: 14px 12px !important; }
  .approval-item-top { margin-bottom: 10px; }
  .approval-type-tag, .approval-status { font-size: 11px; padding: 3px 9px; }
  .approval-item-body { padding-top: 10px; }
  .approval-item-row { margin-bottom: 7px; }
  .approval-label { width: 75px; font-size: 12.5px; }
  .approval-value { font-size: 12.5px; }
  .approval-item-foot { margin-top: 8px; padding-top: 9px; gap: 8px; }
  .approval-time { font-size: 11px; }
  .approval-actions { gap: 8px; }
  .approval-btn { font-size: 12px; padding: 6px 16px; }
  .approval-retry, .approval-more { padding: 12px; font-size: 13px; }
}
</style>
