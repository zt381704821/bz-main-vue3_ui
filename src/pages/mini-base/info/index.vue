<template>
  <view class="info-page">
    <app-nav-bar theme="white" title="个人信息" />

    <view class="info-card">
      <view class="info-row">
        <text class="info-label">工号</text>
        <view class="info-value-wrap">
          <text class="info-value info-value--pin">{{ pin }}</text>
          <view class="info-copy" hover-class="info-copy--active" :hover-stay-time="80" @tap="copyPin">
            <app-svg name="copy" size="26rpx" tone="muted" />
          </view>
        </view>
      </view>

      <view class="info-row">
        <text class="info-label">姓名</text>
        <text class="info-value">{{ name }}</text>
      </view>

      <view class="info-row">
        <text class="info-label">卡号</text>
        <text class="info-value">{{ card }}</text>
      </view>

      <view class="info-row">
        <text class="info-label">部门名称</text>
        <text class="info-value">{{ deptname }}</text>
      </view>

      <view class="info-row">
        <text class="info-label">手机号</text>
        <text class="info-value">{{ mobile }}</text>
      </view>

      <view class="info-row">
        <text class="info-label">入职日期</text>
        <text class="info-value">{{ hiredday }}</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '@/stores/user'

const pin = ref('--')
const name = ref('--')
const card = ref('--')
const deptname = ref('--')
const mobile = ref('--')
const hiredday = ref('--')

onShow(() => {
  const u = useUserStore()
  pin.value = u.pin || '--'
  name.value = u.name || '--'
  card.value = u.card || '--'
  deptname.value = u.deptname || '--'
  mobile.value = u.mobile || '--'
  hiredday.value = u.hiredday || '--'
})

function copyPin() {
  if (!pin.value || pin.value === '--') return
  uni.setClipboardData({
    data: pin.value,
    success: () => uni.showToast({ title: '工号已复制', icon: 'none' })
  })
}
</script>

<style lang="scss" scoped>
.info-page {
  min-height: 100vh;
  padding: 16rpx 24rpx calc(48rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
  background: #F4F6F9;
  color: #1A1D28;
}

/* 设计稿中导航与页面同为浅底，不显示分隔线 */
.info-page :deep(.app-nav--white) {
  border-bottom: 0;
}

.info-card {
  border-radius: 24rpx;
  background: #FFFFFF;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.05);
}

.info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-sizing: border-box;
  min-height: 104rpx;
  padding: 0 28rpx;
}

.info-row + .info-row {
  border-top: 1rpx solid #F1F4F8;
}

/* 标签：与「我的」菜单行同一套字号字重 */
.info-label {
  flex-shrink: 0;
  font-size: 28rpx;
  font-weight: 400;
  line-height: 1.4;
  color: #1A1D28;
}

.info-value-wrap {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex: 1;
  min-width: 0;
  margin-left: 24rpx;
}

.info-value {
  flex: 1;
  min-width: 0;
  font-size: 28rpx;
  line-height: 1.4;
  color: #4A5568;
  text-align: right;
  overflow-wrap: anywhere;
  word-break: break-word;
}

/* 工号属于可复制的次要信息，颜色更淡 */
.info-value--pin {
  color: #8A94A6;
}

.info-copy {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 48rpx;
  height: 48rpx;
  margin-left: 8rpx;
  border-radius: 50%;
}

.info-copy--active {
  background: #F1F5FA;
}

@media (min-width: 600px) {
  .info-page {
    padding: 8px 20px calc(24px + env(safe-area-inset-bottom));
    max-width: 680px;
    margin: 0 auto;
  }
  .info-card {
    border-radius: 12px;
  }
  .info-row {
    min-height: 54px;
    padding: 0 16px;
  }
  .info-label {
    font-size: 14px;
  }
  .info-value {
    font-size: 14px;
  }
  .info-copy {
    width: 24px;
    height: 24px;
    margin-left: 4px;
  }
  .info-copy :deep(.app-svg) {
    width: 13px !important;
    height: 13px !important;
  }
}
</style>
