<template>
  <view class="message-page ux-safe-tabbar">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" :show-back="false" />

    <!-- 标题行 -->
    <view class="msg-top">
      <text class="msg-title">消息中心</text>
      <text class="msg-readall" @tap="onReadAll">全部已读</text>
    </view>

    <!-- 统计卡 -->
    <view class="msg-stats">
      <view class="msg-stat">
        <view class="msg-stat-row">
          <view class="msg-stat-icon"><app-svg name="mail" size="34rpx" /></view>
          <text class="msg-stat-num">{{ messageLoading ? '--' : unreadTotal }}</text>
        </view>
        <text class="msg-stat-label">未读消息</text>
      </view>
      <!-- 待处理 / 今日提醒 暂无对应接口字段，先占位显示 -->
      <view class="msg-stat">
        <view class="msg-stat-row">
          <view class="msg-stat-icon"><app-svg name="bell" size="34rpx" /></view>
          <text class="msg-stat-num">--</text>
        </view>
        <text class="msg-stat-label">待处理</text>
      </view>
      <view class="msg-stat">
        <view class="msg-stat-row">
          <view class="msg-stat-icon"><app-svg name="calendar" size="34rpx" /></view>
          <text class="msg-stat-num">--</text>
        </view>
        <text class="msg-stat-label">今日提醒</text>
      </view>
    </view>

    <!-- 消息列表 -->
    <view class="msg-list-wrap">
      <view v-if="messageError" class="msg-retry" role="button" @tap="loadMsgCount">点击重新加载</view>
      <view
        v-for="item in menuList"
        :key="item.name"
        class="msg-card"
        @click="chooseMessage(item)"
      >
        <view class="msg-card-left">
          <view class="msg-icon-circle">
            <app-svg name="inbox" size="40rpx" />
          </view>
        </view>
        <view class="msg-card-center">
          <view class="msg-card-title-row">
            <text class="msg-card-title">{{ item.title }}</text>
            <view v-if="!messageError && !messageLoading && item.name === 'todoMsg' && item.msg.count > 0" class="msg-badge-num">
              {{ item.msg.count > 99 ? '99+' : item.msg.count }}
            </view>
            <view v-else-if="!messageError && !messageLoading && item.msg.count > 0" class="msg-badge-dot"></view>
          </view>
          <text class="msg-card-desc">{{ messageLoading ? '正在加载…' : messageError ? '暂时无法获取消息' : item.msg.lastContent || '暂无新消息' }}</text>
        </view>
        <view class="msg-card-right">
          <text class="msg-card-date">{{ item.msg.lastDate }}</text>
          <app-svg name="chevron-right" size="28rpx" tone="muted" />
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { getApplyList } from '@/api/attendance/apply'
import { syncTabBar, setMessageBadgeTotal } from '@/utils/tabbar'
import { createLatestRequest } from '@/utils/latest-request'

const menuList = ref([
  {
    name: 'todoMsg',
    title: '待办消息',
    msg: { count: 0, lastContent: '', lastDate: '' }
  }
])

const messageLoading = ref(false)
const messageError = ref(false)
const latestMessage = createLatestRequest()

const unreadTotal = computed(() =>
  menuList.value.reduce((sum, item) => sum + (item.msg.count || 0), 0)
)

onShow(() => {
  syncTabBar(0)
  loadMsgCount()
})

async function loadMsgCount() {
  const requestId = latestMessage.begin()
  messageLoading.value = true
  messageError.value = false
  try {
    const res = await getApplyList({ scope: 'approve', status: 'pending', page: 1, pageSize: 1 }, true)
    if (!latestMessage.isCurrent(requestId)) return
    if (!res || res.code !== 200 || !res.data || !Array.isArray(res.data.list)) throw new Error('Invalid response')
    const { list, total } = res.data
    const count = Number(total)
    if (total === undefined || total === null || total === '' || !Number.isFinite(count) || count < 0) throw new Error('Invalid total')
    const first = list[0] || {}
    menuList.value[0].msg = {
      count,
      lastContent: first.typeLabel ? first.typeLabel + '申请' : '',
      lastDate: first.applyTime ? String(first.applyTime).slice(5, 10) : ''
    }
    // 待办消息总数同步到 TabBar「消息」图标右上角角标
    setMessageBadgeTotal(count)
  } catch (error) {
    if (latestMessage.isCurrent(requestId)) messageError.value = true
  } finally {
    if (latestMessage.isCurrent(requestId)) messageLoading.value = false
  }
}

function chooseMessage(item) {
  uni.navigateTo({ url: '/pages/message/detail/index?type=' + item.name })
}

// 暂无批量已读接口，这里只做一次数据刷新
function onReadAll() {
  loadMsgCount()
  uni.showToast({ title: '已刷新消息', icon: 'none' })
}
</script>

<style lang="scss" scoped>
page {
  background-color: #F4F7FA;
}

.message-page {
  width: 100%;
  min-height: 100vh;
  box-sizing: border-box;
  background: #F4F7FA;
}

/* ========== 标题行 ========== */
.msg-top {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  width: 100%;
  max-width: 720px;
  margin: 0 auto;
  padding: 20rpx 40rpx 0;
  box-sizing: border-box;
}

.msg-title {
  font-size: 48rpx;
  font-weight: 700;
  line-height: 1.35;
  letter-spacing: 1rpx;
  color: #1A1D28;
}

.msg-readall {
  font-size: 26rpx;
  font-weight: 600;
  color: #0B63CE;
  padding: 8rpx 0 8rpx 20rpx;
}

/* ========== 统计卡 ========== */
.msg-stats {
  display: flex;
  gap: 16rpx;
  width: 100%;
  max-width: 720px;
  margin: 0 auto;
  padding: 24rpx 32rpx 0;
  box-sizing: border-box;
}

.msg-stat {
  flex: 1;
  min-width: 0;
  padding: 20rpx 16rpx;
  box-sizing: border-box;
  background: #FFFFFF;
  border: 1rpx solid #EEF1F6;
  border-radius: 16rpx;
}

.msg-stat-row {
  display: flex;
  align-items: center;
}

.msg-stat-icon {
  width: 56rpx;
  height: 56rpx;
  margin-right: 12rpx;
  border-radius: 12rpx;
  background: #E6F0FD;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.msg-stat-num {
  font-size: 40rpx;
  font-weight: 700;
  line-height: 1.1;
  color: #1A1D28;
}

.msg-stat-label {
  display: block;
  margin-top: 12rpx;
  font-size: 22rpx;
  line-height: 1.4;
  color: #7A869A;
}

/* ========== 消息列表 ========== */
.msg-list-wrap {
  width: 100%;
  max-width: 720px;
  margin: 0 auto;
  padding: 24rpx 32rpx 0;
  box-sizing: border-box;
}

.msg-card {
  display: flex;
  align-items: center;
  background: #FFFFFF;
  border: 1rpx solid #EEF1F6;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 16rpx;
  transition: transform 160ms ease-out;
}

.msg-card:active {
  transform: scale(0.99);
}

.msg-card-left {
  flex-shrink: 0;
  margin-right: 20rpx;
}

.msg-icon-circle {
  width: 76rpx;
  height: 76rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #E6F0FD;
}

.msg-card-center {
  flex: 1;
  min-width: 0;
}

.msg-card-title-row {
  display: flex;
  align-items: center;
}

.msg-card-title {
  font-size: 30rpx;
  font-weight: 600;
  color: #1A1D28;
}

.msg-badge-num {
  margin-left: 12rpx;
  background: #FF1744;
  color: #FFFFFF;
  font-size: 20rpx;
  font-weight: 600;
  min-width: 36rpx;
  height: 36rpx;
  line-height: 36rpx;
  text-align: center;
  padding: 0 10rpx;
  border-radius: 18rpx;
}

.msg-badge-dot {
  margin-left: 12rpx;
  width: 14rpx;
  height: 14rpx;
  background: #FF1744;
  border-radius: 50%;
}

.msg-card-desc {
  display: block;
  margin-top: 8rpx;
  font-size: 24rpx;
  color: #7A869A;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.msg-card-right {
  flex-shrink: 0;
  margin-left: 16rpx;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.msg-card-date {
  font-size: 22rpx;
  color: #9AA6B6;
  margin-bottom: 4rpx;
}

.msg-retry {
  color: #0B63CE;
  padding: 16rpx 8rpx;
  font-size: 26rpx;
}

@media (min-width: 600px) {
  .msg-top { padding: 10px 20px 0; }
  .msg-title { font-size: 24px; }
  .msg-readall { font-size: 13px; }
  .msg-stats { padding: 12px 16px 0; gap: 8px; }
  .msg-stat { padding: 10px 8px; border-radius: 8px; }
  .msg-stat-icon { width: 28px; height: 28px; margin-right: 6px; border-radius: 6px; }
  .msg-stat-icon :deep(.app-svg) { width: 17px !important; height: 17px !important; }
  .msg-stat-num { font-size: 20px; }
  .msg-stat-label { margin-top: 6px; font-size: 11px; }
  .msg-list-wrap { padding: 12px 16px 0; }
  .msg-card { padding: 12px; margin-bottom: 8px; border-radius: 8px; }
  .msg-card-left { margin-right: 10px; }
  .msg-icon-circle { width: 38px; height: 38px; }
  .msg-icon-circle :deep(.app-svg) { width: 20px !important; height: 20px !important; }
  .msg-card-title { font-size: 15px; }
  .msg-badge-num { margin-left: 6px; font-size: 10px; min-width: 18px; height: 18px; line-height: 18px; padding: 0 5px; border-radius: 9px; }
  .msg-badge-dot { margin-left: 6px; width: 7px; height: 7px; }
  .msg-card-desc { margin-top: 4px; font-size: 12px; }
  .msg-card-right { margin-left: 8px; }
  .msg-card-right :deep(.app-svg) { width: 14px !important; height: 14px !important; }
  .msg-card-date { margin-bottom: 2px; font-size: 11px; }
  .msg-retry { padding: 8px 4px; font-size: 13px; }
}
</style>
