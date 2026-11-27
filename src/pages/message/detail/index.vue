<template>
  <view class="todo-page">
    <app-nav-bar theme="white" :title="title || '消息详情'" />

    <!-- 顶部渐变头：待审批数量 -->
    <view class="todo-hero">
      <view v-if="type === 'todoMsg'" class="todo-hero-num-row">
        <text class="todo-hero-num">{{ total }}</text>
        <text class="todo-hero-unit">条待审批</text>
      </view>
    </view>

    <!-- 列表 -->
    <scroll-view class="todo-list" scroll-y @scrolltolower="loadMore">
      <view v-for="item in list" :key="item.id" class="todo-card" @click="openDetail(item)">
        <view class="todo-card-top">
          <view class="todo-tag" :class="'tag-' + item.typeName">{{ item.typeLabel || '申请' }}</view>
          <view class="todo-status" :class="'status-' + item.status">{{ item.statusLabel || '待审批' }}</view>
        </view>
        <view class="todo-card-title">
          <view v-if="item.unread" class="todo-dot"></view>
          <text class="todo-card-title-text">{{ item.title }}</text>
        </view>
        <view class="todo-card-desc">{{ item.content }}</view>
        <view class="todo-card-foot">
          <text class="todo-card-time">{{ item.createTime }}</text>
          <view v-if="item.status === 'pending' && item.canApprove !== false" class="todo-actions">
            <view class="todo-btn reject" @click.stop="onReject(item)">驳回</view>
            <view class="todo-btn pass" @click.stop="onPass(item)">通过</view>
          </view>
        </view>
      </view>

      <view v-if="loadError" class="todo-tip" role="button" @click="loadList">加载失败，点击重试</view>
      <view v-if="!loading && !loadError && list.length === 0" class="todo-empty">
        <app-svg name="folder" size="48rpx" tone="muted" />
        <text class="todo-empty-text">{{ type === 'todoMsg' ? '暂无待办事项' : '该类型消息暂未接入' }}</text>
      </view>
      <view v-if="loading" class="todo-tip">加载中...</view>
      <view v-if="noMore && list.length > 0" class="todo-tip">— 没有更多了 —</view>
      <view class="todo-safe"></view>
    </scroll-view>

    <!-- 详情抽屉 -->
    <view v-if="showPopup" class="pop-mask" @click="closePopup">
      <view class="pop-panel" @click.stop>
        <view class="pop-bar"></view>
        <view class="pop-head">
          <text class="pop-title">{{ detailData.typeLabel || title }}</text>
          <view class="pop-close" @click="closePopup"><app-svg name="close" size="28rpx" tone="muted" /></view>
        </view>
        <scroll-view class="pop-body" scroll-y>
          <view class="pop-headline">{{ detailData.title }}</view>
          <view class="pop-subline">{{ detailData.createTime }}</view>
          <view class="pop-status-row">
            <view class="todo-status" :class="'status-' + detailData.status">{{ detailData.statusLabel || '待审批' }}</view>
          </view>
          <view v-if="detailData.extra" class="pop-rows">
            <view v-for="(v, k) in detailData.extra" :key="k" class="pop-row">
              <text class="pop-label">{{ k }}</text>
              <text class="pop-value">{{ v }}</text>
            </view>
          </view>
        </scroll-view>
        <!-- 审批操作：与「我的审批-待审批」一致（§4.13 / §4.14） -->
        <view v-if="detailData.status === 'pending' && detailData.canApprove !== false" class="pop-foot">
          <view class="todo-btn reject" @click.stop="onReject(detailData)">驳回</view>
          <view class="todo-btn pass" @click.stop="onPass(detailData)">通过</view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getApplyList } from '@/api/attendance/apply'
import { useAttendanceApproval } from '@/composables/use-attendance-approval'

const type = ref('')
const title = ref('')
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const noMore = ref(false)
const loading = ref(false)
const loadError = ref(false)
const showPopup = ref(false)
const detailData = ref({})

onLoad((options) => {
  type.value = (options && options.type) || 'todoMsg'
  const map = {
    todoMsg: '待办消息',
    warnMsg: '告警消息',
    remindMsg: '提醒消息',
    notifyMsg: '通知消息',
    visTendency: '访客动态',
    bulletinBoard: '通知公告',
    systemRemind: '系统提醒'
  }
  title.value = map[type.value] || '消息详情'
  loadList()
})

function normalize(it) {
  const typeLabel = it.typeLabel || ''
  const timeRange = it.startTime ? (it.startTime + (it.endTime ? ' ~ ' + it.endTime : '')) : ''
  const itemTitle = (it.employeeName ? it.employeeName + '的' : '') + (typeLabel ? typeLabel + '申请' : '审批申请')
  const content = [it.leaveTypeName, timeRange, it.remark].filter(Boolean).join(' · ')
  const extra = {}
  const kv = [
    ['单号', it.applicationNo], ['工号', it.pin], ['申请人', it.employeeName],
    ['类型', typeLabel], ['假期类型', it.leaveTypeName],
    ['开始时间', it.startTime], ['结束时间', it.endTime],
    ['状态', it.statusLabel], ['拒绝原因', it.rejectReason], ['备注', it.remark]
  ]
  kv.forEach(pair => { if (pair[1]) extra[pair[0]] = pair[1] })
  return Object.assign({}, it, {
    title: itemTitle,
    content: content,
    createTime: it.applyTime || '',
    unread: it.status === 'pending',
    avatar: '',
    extra: extra
  })
}

function loadList() {
  if (loading.value || noMore.value) return
  if (type.value !== 'todoMsg') {
    list.value = []
    noMore.value = true
    return
  }
  loading.value = true
  loadError.value = false
  getApplyList({
    scope: 'approve',
    status: 'pending',
    page: page.value,
    pageSize: pageSize
  }).then(res => {
    loading.value = false
    if (res && res.code === 200 && res.data) {
      total.value = res.data.total !== undefined ? res.data.total : total.value
      const nl = (res.data.list || []).map(it => normalize(it))
      list.value = page.value === 1 ? nl : [...list.value, ...nl]
      noMore.value = nl.length < pageSize
    } else { loadError.value = true }
  }).catch(() => { loading.value = false; loadError.value = true })
}

function refreshAfterAction() {
  showPopup.value = false
  page.value = 1
  list.value = []
  noMore.value = false
  loadList()
}

const {
  promptApprove: onPass,
  promptReject: onReject
} = useAttendanceApproval({ onSuccess: refreshAfterAction })

function loadMore() {
  if (!noMore.value && !loading.value) {
    if (!loadError.value) page.value++
    loadList()
  }
}

function openDetail(item) {
  detailData.value = item
  showPopup.value = true
}

function closePopup() {
  showPopup.value = false
}
</script>

<style lang="scss" scoped>
page { background-color: #F4F7FA; }

.todo-page { display: flex; flex-direction: column; height: 100vh; background: #F4F7FA; }

/* 顶部渐变头 */
.todo-hero { position: relative; overflow: hidden; padding: 28rpx 32rpx 44rpx; background: linear-gradient(135deg, #0B63CE, #4DA8E5); }
.todo-hero::after { content: ''; position: absolute; right: -60rpx; bottom: -80rpx; width: 260rpx; height: 260rpx; border-radius: 50%; background: rgba(255,255,255,0.10); }
.todo-hero-num-row { position: relative; z-index: 1; display: flex; align-items: baseline; margin-top: 20rpx; }
.todo-hero-num { font-size: 64rpx; font-weight: 700; color: #fff; line-height: 1; }
.todo-hero-unit { margin-left: 12rpx; font-size: 24rpx; color: rgba(255,255,255,0.82); }

/* 列表卡片 */
.todo-list { width: 100%; max-width: 720px; margin: 0 auto; flex: 1; padding: 24rpx 32rpx 0; box-sizing: border-box; }
.todo-card { background: #fff; border-radius: 20rpx; padding: 28rpx; margin-bottom: 20rpx; box-shadow: 0 2rpx 16rpx rgba(17,45,78,0.06); transition: transform 0.12s; }
.todo-card:active { transform: scale(0.99); }
.todo-card-top { display: flex; align-items: center; justify-content: space-between; }
.todo-tag { font-size: 22rpx; color: #fff; padding: 6rpx 18rpx; border-radius: 8rpx; background: #0B63CE; }
.tag-1 { background: #FF9800; }
.tag-2 { background: #0B63CE; }
.tag-3 { background: #FF5252; }
.tag-4 { background: #9C27B0; }
.tag-5 { background: #4CAF50; }
.todo-status { font-size: 22rpx; padding: 6rpx 18rpx; border-radius: 999rpx; background: #FFF3E0; color: #FF9800; }
.status-pending { background: #FFF3E0; color: #FF9800; }
.status-approved { background: #E8F5E9; color: #4CAF50; }
.status-rejected { background: #FFEBEE; color: #FF5252; }
.status-cancelled { background: #F0F2F5; color: #9AA3AF; }
.todo-card-title { display: flex; align-items: center; margin-top: 20rpx; }
.todo-dot { width: 14rpx; height: 14rpx; border-radius: 50%; background: #FF3B30; margin-right: 12rpx; flex-shrink: 0; }
.todo-card-title-text { font-size: 30rpx; font-weight: 600; color: #1A1A1A; }
.todo-card-desc { overflow-wrap: anywhere; margin-top: 12rpx; font-size: 24rpx; line-height: 1.6; color: #7A869A; }
.todo-card-foot { display: flex; align-items: center; justify-content: space-between; margin-top: 22rpx; padding-top: 20rpx; border-top: 1rpx solid #F2F4F7; }
.todo-card-time { font-size: 22rpx; color: #B0B7C3; }
.todo-actions { display: flex; gap: 16rpx; }

.todo-btn { font-size: 24rpx; padding: 10rpx 32rpx; border-radius: 999rpx; }
.todo-btn:active { opacity: 0.7; }
.todo-btn.reject { background: #FFEBEE; color: #FF5252; }
.todo-btn.pass { background: #E8F5E9; color: #4CAF50; }

.todo-empty { display: flex; flex-direction: column; align-items: center; padding: 140rpx 0 40rpx; }
.todo-empty-text { margin-top: 20rpx; font-size: 28rpx; color: #9AA3AF; }
.todo-tip { text-align: center; padding: 36rpx 0; font-size: 24rpx; color: #B0B7C3; }
.todo-safe { height: calc(40rpx + env(safe-area-inset-bottom)); }

/* 详情抽屉 */
.pop-mask { position: fixed; left: 0; right: 0; top: 0; bottom: 0; background: rgba(17,38,64,0.45); z-index: 1000; display: flex; flex-direction: column; justify-content: flex-end; animation: popFade 0.2s ease-out; }
.pop-panel { width: 100%; max-height: 78vh; background: #fff; border-radius: 28rpx 28rpx 0 0; display: flex; flex-direction: column; animation: popUp 0.26s cubic-bezier(0.25, 0.9, 0.35, 1); }
@keyframes popFade { from { opacity: 0; } to { opacity: 1; } }
@keyframes popUp { from { transform: translateY(100%); } to { transform: translateY(0); } }
.pop-bar { width: 72rpx; height: 8rpx; border-radius: 4rpx; background: #E3E8EF; margin: 16rpx auto 0; }
.pop-head { display: flex; align-items: center; justify-content: space-between; padding: 16rpx 32rpx 24rpx; border-bottom: 1rpx solid #F2F4F7; }
.pop-title { font-size: 30rpx; font-weight: 600; color: #1A1A1A; }
.pop-close { font-size: 30rpx; color: #9AA3AF; padding: 4rpx 12rpx; }
.pop-body { flex: 1 1 auto; min-height: 0; max-height: 54vh; padding: 28rpx 32rpx; box-sizing: border-box; }
.pop-headline { font-size: 32rpx; font-weight: 600; color: #1A1A1A; line-height: 1.5; }
.pop-subline { margin-top: 10rpx; font-size: 24rpx; color: #B0B7C3; }
.pop-status-row { margin-top: 20rpx; }
.pop-rows { margin-top: 24rpx; background: #F7F9FC; border-radius: 16rpx; padding: 8rpx 24rpx; }
.pop-row { display: flex; padding: 18rpx 0; border-bottom: 1rpx solid #EDF0F5; }
.pop-row:last-child { border-bottom: none; }
.pop-label { width: 150rpx; flex-shrink: 0; font-size: 26rpx; color: #9AA3AF; }
.pop-value { flex: 1; font-size: 26rpx; color: #333; word-break: break-all; }
.pop-foot { display: flex; gap: 24rpx; padding: 20rpx 32rpx calc(40rpx + env(safe-area-inset-bottom)); border-top: 1rpx solid #F2F4F7; }
.pop-foot .todo-btn { flex: 1; text-align: center; padding: 22rpx 0; font-size: 30rpx; border-radius: 16rpx; }
.pop-head, .pop-foot { flex-shrink: 0; }
@media (min-width: 600px) and (max-width: 1023px) {
  .todo-hero { padding: 14px 16px 22px; }
  .todo-hero::after { right: -30px; bottom: -40px; width: 130px; height: 130px; }
  .todo-hero-num-row { margin-top: 10px; }
  .todo-hero-num { font-size: 32px; }
  .todo-hero-unit { margin-left: 6px; font-size: 12px; }
  .todo-list { padding: 12px 16px 0; }
  .todo-card { padding: 14px; margin-bottom: 10px; border-radius: 10px; }
  .todo-tag, .todo-status { font-size: 11px; padding: 3px 9px; }
  .todo-card-title { margin-top: 10px; }
  .todo-dot { width: 7px; height: 7px; margin-right: 6px; }
  .todo-card-title-text { font-size: 15px; }
  .todo-card-desc { margin-top: 6px; font-size: 12px; }
  .todo-card-foot { margin-top: 11px; padding-top: 10px; flex-wrap: wrap; gap: 8px; }
  .todo-card-time { font-size: 11px; }
  .todo-actions { gap: 8px; }
  .todo-btn { font-size: 12px; padding: 5px 16px; }
  .todo-empty { padding: 70px 0 20px; }
  .todo-empty-text { margin-top: 10px; font-size: 14px; }
  .todo-tip { padding: 18px 0; font-size: 12px; }
  .pop-panel { max-width: 720px; margin: 0 auto; border-radius: 14px 14px 0 0; }
  .pop-bar { width: 36px; height: 4px; margin-top: 8px; }
  .pop-head { padding: 8px 16px 12px; }
  .pop-title { font-size: 15px; }
  .pop-body { padding: 14px 16px; }
  .pop-headline { font-size: 16px; }
  .pop-subline { margin-top: 5px; font-size: 12px; }
  .pop-status-row { margin-top: 10px; }
  .pop-rows { margin-top: 12px; padding: 4px 12px; }
  .pop-row { padding: 9px 0; }
  .pop-label { width: 75px; font-size: 13px; }
  .pop-value { font-size: 13px; }
  .pop-foot { gap: 12px; padding: 10px 16px calc(20px + env(safe-area-inset-bottom)); }
  .pop-foot .todo-btn { padding: 11px 0; font-size: 15px; border-radius: 8px; }
}
</style>
