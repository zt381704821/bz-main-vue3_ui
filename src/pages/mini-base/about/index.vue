<template>
  <view class="about-container">
    <app-nav-bar theme="white" title="关于我们" />

    <view class="header-section">
      <view class="about-logo-wrap">
        <image class="about-logo" :src="appInfo.logo" mode="aspectFit"></image>
      </view>
      <view class="about-title">
        <text class="about-title-text">IOE</text>
        <text class="about-subtitle">一体化办公服务平台</text>
      </view>
    </view>

    <view class="content-section">
      <view class="menu-list">
        <view class="list-cell">
          <view class="menu-item-box">
            <view>应用名称</view>
            <view class="text-right">{{ appInfo.name }}</view>
          </view>
        </view>
        <view class="list-cell">
          <view class="menu-item-box">
            <view>版本信息</view>
            <view class="text-right">v{{ version }}</view>
          </view>
        </view>
        <view class="list-cell">
          <view class="menu-item-box">
            <view>技术支持</view>
            <view class="text-right">IOE</view>
          </view>
        </view>
      </view>
    </view>

    <view class="copyright">
      <view>Copyright &copy; {{ year }} IOE</view>
      <view>All Rights Reserved.</view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import config from '@/config'

const appInfo = config.appInfo || {}
const version = ref(appInfo.version || '')
const year = new Date().getFullYear()
</script>

<style lang="scss" scoped>
  .about-container {
    min-height: 100vh;
    box-sizing: border-box;
    padding: 48rpx 28rpx;
    background: linear-gradient(180deg, #E6F1FA 0%, #F4F7FA 48%, #F4F7FA 100%);
  }

  /* 导航与页面背景同色并铺满整宽，避免顶部出现白色色块 */
  .about-container :deep(.app-nav--white) {
    margin: -48rpx -28rpx 48rpx;
    border-bottom: 0;
    background: transparent;
  }

  .copyright {
    margin-top: 48rpx;
    text-align: center;
    line-height: 1.7;
    color: #9AA3AF;
    font-size: 22rpx;
  }

  .header-section {
    display: flex;
    padding: 30rpx 0 50rpx;
    flex-direction: column;
    align-items: center;
  }

  .about-logo-wrap {
    width: 180rpx;
    height: 180rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1rpx solid rgba(255, 255, 255, 0.92);
    border-radius: 44rpx;
    background: rgba(255, 255, 255, 0.78);
    box-shadow:
      inset 0 2rpx 0 rgba(255, 255, 255, 0.86),
      0 12rpx 32rpx rgba(17, 45, 78, 0.1);
  }

  .about-logo {
    width: 168rpx;
    height: 56rpx;
  }

  .about-title {
    margin-top: 24rpx;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .about-title-text {
    font-size: 40rpx;
    font-weight: 700;
    color: #1A1D28;
  }

  .about-subtitle {
    margin-top: 8rpx;
    font-size: 24rpx;
    color: #657287;
  }

  .content-section {
    max-width: 720px;
    margin: 0 auto;
    overflow: hidden;
    border: 1rpx solid rgba(255, 255, 255, 0.94);
    border-radius: 20rpx;
    background: rgba(255, 255, 255, 0.88);
    box-shadow:
      inset 0 2rpx 0 rgba(255, 255, 255, 0.8),
      0 10rpx 28rpx rgba(17, 45, 78, 0.07);
  }

  .list-cell {
    padding: 0 28rpx;
    border-bottom: 1rpx solid #EEF1F5;
  }

  .list-cell:last-child {
    border-bottom: 0;
  }

  .menu-item-box {
    min-height: 104rpx;
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: #1A1D28;
    font-size: 28rpx;
  }

  .text-right {
    min-width: 0;
    overflow-wrap: anywhere;
    text-align: right;
    color: #657287;
    font-size: 26rpx;
  }
</style>
