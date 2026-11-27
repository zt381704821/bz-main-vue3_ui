<template>
  <view class="setting-container">
    <app-nav-bar theme="white" title="应用设置" />

    <view class="menu-list">
      <view class="list-cell list-cell-arrow" @click="handleToPwd">
        <view class="menu-item-box">
          <app-svg class="menu-icon" name="shield" size="36rpx" />
          <view>修改密码</view>
        </view>
      </view>
      <view class="list-cell list-cell-arrow" @click="handleToUpgrade">
        <view class="menu-item-box">
          <app-svg class="menu-icon" name="refresh" size="36rpx" />
          <view>检查更新</view>
        </view>
      </view>
      <view class="list-cell list-cell-arrow" @click="handleCleanTmp">
        <view class="menu-item-box">
          <app-svg class="menu-icon" name="files" size="36rpx" />
          <view>清理缓存</view>
        </view>
      </view>
    </view>
    <view class="logout-card" @click="handleLogout">
      <text>退出登录</text>
    </view>
  </view>
</template>

<script setup>
import { useUserStore } from '@/stores/user'

const user = useUserStore()

function handleToPwd() {
  uni.navigateTo({ url: '/pages/mini-base/pwd/index' })
}

function handleToUpgrade() {
  uni.showToast({ title: '模块建设中~', icon: 'none' })
}

function handleCleanTmp() {
  uni.showToast({ title: '模块建设中~', icon: 'none' })
}

function handleLogout() {
  uni.showModal({
    title: '提示',
    content: '确定注销并退出系统吗？',
    success: (res) => {
      if (!res.confirm) return
      user.logout().finally(() => {
        uni.reLaunch({ url: '/pages/login' })
      })
    }
  })
}
</script>

<style lang="scss" scoped>
  .setting-container {
    box-sizing: border-box;
    min-height: 100vh;
    padding: 12rpx 28rpx calc(40rpx + env(safe-area-inset-bottom));
    background: #F4F7FA;
  }

  /* 导航铺满整宽并与页面底色一致 */
  .setting-container :deep(.app-nav--white) {
    margin: -12rpx -28rpx 12rpx;
    border-bottom: 0;
    background: transparent;
  }
  .menu-list {
    max-width: 720px;
    margin: 28rpx auto 0;
    overflow: hidden;
    border: 1rpx solid #e8edf3;
    border-radius: 16rpx;
    box-shadow: 0 3rpx 14rpx rgba(17, 45, 78, 0.04);
  }
  .list-cell {
    min-height: 104rpx;
    display: flex;
    align-items: center;
    padding: 24rpx 32rpx;
    color: #1a1d28;
    font-size: 28rpx;
  }
  .list-cell:last-child::after { display: none; }
  .menu-icon { margin-right: 22rpx; }
  .logout-card {
    box-sizing: border-box;
    max-width: 720px;
    min-height: 96rpx;
    margin: 40rpx auto 0;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 22rpx;
    border: 1rpx solid #ed817b;
    border-radius: 14rpx;
    background: #fff;
    color: #e6443b;
    font-size: 30rpx;
  }
</style>
