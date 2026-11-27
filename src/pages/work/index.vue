<template>
  <view class="workbench-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" :show-back="false" />

    <view class="wb-body">
      <text class="wb-page-title">工作台</text>

      <!-- 模块区块由配置驱动，后续消费、门禁只需追加 section -->
      <view class="wb-section" v-for="section in moduleSections" :key="section.key">
        <view class="wb-section-head">
          <app-svg :name="section.icon" size="36rpx" />
          <text class="wb-section-title">{{ section.title }}</text>
        </view>

        <view class="wb-grid">
          <view
            class="wb-card"
            v-for="item in section.items"
            :key="item.key"
            hover-class="wb-card--active"
            :hover-stay-time="80"
            @tap="onModuleTap(item)"
          >
            <view class="wb-card-icon">
              <app-svg :name="item.icon" size="68rpx" />
            </view>
            <text class="wb-card-name">{{ item.name }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { onShow } from '@dcloudio/uni-app'
import { isStaff } from '@/api/visitor'
import { syncTabBar } from '@/utils/tabbar'

// 每个模块项必须带 route（工作台内均为普通页，走 navigateTo）
const moduleSections = [
  {
    key: 'visitor',
    title: '访客管理',
    icon: 'users-filled',
    items: [
      { key: 'invitation', name: '待预约', icon: 'inbox', route: '/pages/mini-vis/index' },
      { key: 'approval', name: '访客审批', icon: 'shield', route: '/pages/mini-vis/approval/index', staffOnly: true },
      { key: 'inviteRecord', name: '我的预约', icon: 'files', route: '/pages/mini-vis/invite-record/index' },
      { key: 'visitRecord', name: '来访记录', icon: 'chart', route: '/pages/mini-vis/visit-record/index', staffOnly: true }
    ]
  },
  {
    key: 'attendance',
    title: '考勤管理',
    icon: 'clock',
    items: [
      { key: 'signIn', name: '签到', icon: 'pin', route: '/pages/mini-att/sign/index' },
      { key: 'myAttend', name: '我的考勤', icon: 'calendar', route: '/pages/mini-att/myAtt/index' },
      { key: 'applyStart', name: '发起申请', icon: 'clipboard', route: '/pages/mini-att/apply-start/index' },
      { key: 'myApply', name: '我的申请', icon: 'mail', route: '/pages/mini-att/my-apply/index' },
      { key: 'myApproval', name: '我的审批', icon: 'search', route: '/pages/mini-att/my-approval/index' },
      { key: 'myVacation', name: '我的假期', icon: 'leaf', route: '/pages/mini-att/vacation/index' }
    ]
  }
]

onShow(() => {
  syncTabBar(1)
})

function onModuleTap(item) {
  if (item.staffOnly && !isStaff()) {
    uni.showToast({ title: '该功能仅员工账号可用', icon: 'none' })
    return
  }
  uni.navigateTo({ url: item.route })
}
</script>

<style lang="scss" scoped>
.workbench-page {
  min-height: 100vh;
  background: #F4F7FA;
}

/* ========== 主体 ========== */
.wb-body {
  box-sizing: border-box;
  width: 100%;
  max-width: 768px;
  margin: 0 auto;
  padding: 16rpx 24rpx calc(160rpx + env(safe-area-inset-bottom));
}

.wb-page-title {
  display: block;
  margin: 8rpx 8rpx 28rpx;
  text-align: center;
  color: #1A1D28;
  font-size: 48rpx;
  font-weight: 700;
  line-height: 1.35;
  letter-spacing: 1rpx;
}

/* ========== 区块卡片 ========== */
.wb-section {
  margin-bottom: 28rpx;
  border-radius: 24rpx;
  background: #FFFFFF;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.05);
}

.wb-section:last-child {
  margin-bottom: 0;
}

.wb-section-head {
  display: flex;
  align-items: center;
  height: 88rpx;
  padding: 0 28rpx;
  background: #bbd5f7;
}

.wb-section-title {
  margin-left: 12rpx;
  color: #1A1D28;
  font-size: 30rpx;
  font-weight: 700;
}

/* ========== 图标网格 ========== */
.wb-grid {
  display: flex;
  flex-wrap: wrap;
  padding: 28rpx 12rpx 8rpx;
}

.wb-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 33.333%;
  padding: 4rpx 0 24rpx;
  border-radius: 16rpx;
  transition: transform 0.2s ease, background-color 0.2s ease;
}

/* 小程序端由 hover-class 触发，H5 端由 :active 触发 */
.wb-card--active,
.wb-card:active {
  background: #F4F8FF;
  transform: scale(0.96);
}

.wb-card-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 96rpx;
  height: 96rpx;
  margin-bottom: 14rpx;
  border-radius: 50%;
  background: #E6F0FD;
}

.wb-card-name {
  color: #333A47;
  font-size: 24rpx;
  font-weight: 500;
  line-height: 1.3;
  text-align: center;
  overflow-wrap: anywhere;
}

/* ========== 宽屏适配 ========== */
@media (min-width: 600px) {
  .wb-body {
    padding: 10px 24px 40px;
  }
  .wb-page-title {
    margin: 4px 8px 16px;
    font-size: 24px;
  }
  .wb-section {
    margin-bottom: 16px;
    border-radius: 12px;
  }
  .wb-section-head {
    height: 46px;
    padding: 0 14px;
  }
  .wb-section-head :deep(.app-svg) {
    width: 19px !important;
    height: 19px !important;
  }
  .wb-section-title {
    margin-left: 6px;
    font-size: 16px;
  }
  .wb-grid {
    padding: 14px 6px 4px;
  }
  .wb-card {
    padding: 2px 0 12px;
    border-radius: 8px;
  }
  .wb-card-icon {
    width: 48px;
    height: 48px;
    margin-bottom: 7px;
  }
  .wb-card-icon :deep(.app-svg) {
    width: 34px !important;
    height: 34px !important;
  }
  .wb-card-name {
    font-size: 12px;
  }
}
</style>
