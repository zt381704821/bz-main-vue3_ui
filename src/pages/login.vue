<template>
  <view class="identity-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" :show-back="false" />

    <view class="identity-content">
      <text class="identity-title">身份选择</text>
      <text class="identity-description">请选择您的身份，进入访客与空间服务</text>

      <view class="identity-options">
        <view
          class="identity-option"
          role="button"
          aria-label="员工登录"
          hover-class="identity-option--active"
          :hover-stay-time="80"
          @tap="employeeLogin"
        >
          <view class="identity-icon identity-icon--staff">
            <image class="identity-staff-img" src="/static/images/login/staff-fill.png" mode="aspectFit" />
          </view>
          <view class="identity-copy">
            <text class="identity-name">员工登录</text>
            <text class="identity-note">企业员工，使用工号登录</text>
          </view>
          <app-svg name="chevron-right" size="30rpx" tone="muted" />
        </view>

        <view
          class="identity-option"
          role="button"
          aria-label="访客登录"
          hover-class="identity-option--active"
          :hover-stay-time="80"
          @tap="guestLogin"
        >
          <view class="identity-icon identity-icon--visitor">
            <image class="identity-visitor-img" src="/static/icons/brand/users-filled.png" mode="aspectFit" />
          </view>
          <view class="identity-copy">
            <text class="identity-name">访客登录</text>
            <text class="identity-note">外部访客，预约来访登记</text>
          </view>
          <app-svg name="chevron-right" size="30rpx" tone="muted" />
        </view>
      </view>
    </view>

    <view class="identity-art" aria-hidden="true">
      <image class="identity-art-image" :src="loginVisual" mode="aspectFill" />
    </view>
  </view>
</template>

<script setup>
import { loginVisual } from '@/utils/login-visual'

function employeeLogin() {
  uni.setStorageSync('identityType', 'staff')
  uni.navigateTo({ url: '/pages/staff-login' })
}

function guestLogin() {
  uni.setStorageSync('identityType', 'visitor')
  uni.navigateTo({ url: '/pages/mini-vis/index?from=visitor' })
}
</script>

<style lang="scss" scoped>
.identity-page {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  background: linear-gradient(180deg, #FFFFFF 0%, #F5F9FE 46%, #E9F1FB 100%);
  color: #1A1D28;
}

/* 设计稿中导航与页面同为白底，不显示分隔线 */
.identity-page :deep(.app-nav--white) {
  border-bottom: 0;
}

/* ========== 内容区 ========== */
.identity-content {
  position: relative;
  z-index: 1;
  box-sizing: border-box;
  width: 100%;
  max-width: 480px;
  margin: 0 auto;
  padding: 26rpx 40rpx calc(300rpx + env(safe-area-inset-bottom));
}

.identity-title {
  display: block;
  font-size: 46rpx;
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: 1rpx;
}

.identity-description {
  display: block;
  margin-top: 14rpx;
  color: #5B6B80;
  font-size: 27rpx;
  line-height: 1.5;
}

/* ========== 身份卡片 ========== */
.identity-options {
  display: grid;
  gap: 48rpx;
  margin-top: 92rpx;
}

.identity-option {
  display: flex;
  align-items: center;
  box-sizing: border-box;
  min-height: 150rpx;
  padding: 28rpx;
  border: 1rpx solid #EDF2F9;
  border-radius: 28rpx;
  background: #FFFFFF;
  box-shadow: 0 10rpx 30rpx rgba(23, 73, 138, 0.06);
  transition: background-color 160ms ease, transform 160ms ease;
}

/* 小程序端由 hover-class 触发，H5 端由 :active 触发 */
.identity-option--active,
.identity-option:active {
  background: #F7FAFF;
  transform: scale(0.995);
}

.identity-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 92rpx;
  height: 92rpx;
  border-radius: 50%;
}

.identity-icon--staff {
  background: #E6F0FD;
}

.identity-staff-img {
  width: 56rpx;
  height: 56rpx;
  display: block;
}

.identity-icon--visitor {
  background: #E6F0FD;
}

.identity-visitor-img {
  width: 56rpx;
  height: 56rpx;
  display: block;
}

.identity-copy {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
  margin: 0 24rpx;
}

.identity-name {
  font-size: 34rpx;
  font-weight: 700;
  color: #1A1D28;
}

.identity-note {
  color: #6B7A90;
  font-size: 24rpx;
  line-height: 1.4;
}

/* ========== 底部楼宇装饰 ========== */
.identity-art {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 34vh;
  min-height: 240rpx;
  max-height: 420rpx;
  overflow: hidden;
  pointer-events: none;
}

.identity-art-image {
  width: 100%;
  height: 100%;
  opacity: 0.9;
}

/* 顶部渐隐，与页面底色衔接 */
.identity-art::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, #EFF6FE 0%, rgba(239, 246, 254, 0) 52%);
}

/* ========== 宽屏与低高度适配 ========== */
@media (min-width: 600px) {
  .identity-content {
    padding: 13px 24px calc(160px + env(safe-area-inset-bottom));
  }
  .identity-title {
    font-size: 23px;
  }
  .identity-description {
    margin-top: 7px;
    font-size: 14px;
  }
  .identity-options {
    gap: 24px;
    margin-top: 46px;
  }
  .identity-option {
    min-height: 78px;
    padding: 14px;
    border-radius: 14px;
  }
  .identity-icon {
    width: 46px;
    height: 46px;
  }
  .identity-icon :deep(.app-svg) {
    width: 22px !important;
    height: 22px !important;
  }
  .identity-staff-img,
  .identity-visitor-img {
    width: 28px;
    height: 28px;
  }
  .identity-option > :deep(.app-svg) {
    width: 15px !important;
    height: 15px !important;
  }
  .identity-copy {
    gap: 5px;
    margin: 0 12px;
  }
  .identity-name {
    font-size: 17px;
  }
  .identity-note {
    font-size: 12px;
  }
  .identity-art {
    height: 220px;
    max-height: 220px;
  }
}

@media (max-height: 600px) {
  .identity-art {
    display: none;
  }
  .identity-content {
    padding-bottom: 48rpx;
  }
}

@media (prefers-reduced-motion: reduce) {
  .identity-option {
    transition: none;
  }
}
</style>
