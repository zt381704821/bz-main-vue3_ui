<template>
  <view class="pwd-page">
    <app-nav-bar theme="white" :title="forceChange ? '首次登录修改密码' : '修改密码'" />

    <view class="pwd-card">
      <view class="pwd-item">
        <text class="pwd-label">旧密码</text>
        <input
          class="pwd-input"
          type="password"
          :password="true"
          v-model="oldPassword"
          placeholder="请输入旧密码"
          placeholder-style="color:#CCC"
        />
      </view>
      <view class="pwd-item">
        <text class="pwd-label">新密码</text>
        <input
          class="pwd-input"
          type="password"
          :password="true"
          v-model="newPassword"
          placeholder="请输入新密码（6-16位）"
          placeholder-style="color:#CCC"
        />
      </view>
      <view class="pwd-item" style="border-bottom:none">
        <text class="pwd-label">确认密码</text>
        <input
          class="pwd-input"
          type="password"
          :password="true"
          v-model="confirmPassword"
          placeholder="请再次输入新密码"
          placeholder-style="color:#CCC"
        />
      </view>
    </view>

    <view class="pwd-tips">
      <text class="pwd-tips-title">密码要求：</text>
      <text class="pwd-tips-item">· 长度 6-16 位</text>
      <text class="pwd-tips-item">· 两次输入的新密码需一致</text>
      <text class="pwd-tips-item">· 不能使用默认密码 123456</text>
    </view>

    <view class="pwd-btn-wrap">
      <view class="pwd-btn" role="button" :aria-disabled="submitting" @click="submit">{{ submitting ? '提交中…' : '确认修改' }}</view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onBackPress, onLoad } from '@dcloudio/uni-app'
import { changePassword } from '@/api/auth'
import { useUserStore } from '@/stores/user'
import { hideLoading, showLoading } from '@/composables/use-loading'

const user = useUserStore()

const oldPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')
const submitting = ref(false)
const forceChange = ref(false)

onLoad((options) => {
  forceChange.value = !!(options && (options.force === '1' || options.force === 1))
})

onBackPress(() => {
  if (forceChange.value) {
    uni.showToast({ title: '请先修改默认密码', icon: 'none' })
    return true
  }
  return false
})

function submit() {
  if (submitting.value) return
  if (!oldPassword.value) {
    uni.showToast({ title: '请输入旧密码', icon: 'none' })
    return
  }
  if (!newPassword.value) {
    uni.showToast({ title: '请输入新密码', icon: 'none' })
    return
  }
  if (newPassword.value.length < 6 || newPassword.value.length > 16) {
    uni.showToast({ title: '新密码长度需在6-16位之间', icon: 'none' })
    return
  }
  if (newPassword.value === '123456') {
    uni.showToast({ title: '新密码不能为默认密码123456', icon: 'none' })
    return
  }
  if (!confirmPassword.value) {
    uni.showToast({ title: '请再次输入新密码', icon: 'none' })
    return
  }
  if (newPassword.value !== confirmPassword.value) {
    uni.showToast({ title: '两次输入的新密码不一致', icon: 'none' })
    return
  }
  submitting.value = true
  showLoading({ title: '提交中', mask: true })
  changePassword({
    pin: user.pin,
    oldPassword: oldPassword.value,
    newPassword: newPassword.value
  }).then((res) => {
    hideLoading()
    if (res && res.code === 200) {
      uni.showModal({
        title: '提示',
        content: '密码修改成功，请重新登录',
        showCancel: false,
        success: () => {
          user.logout().finally(() => {
            uni.reLaunch({ url: '/pages/login' })
          })
        }
      })
    } else {
      submitting.value = false
    }
  }).catch(() => {
    hideLoading()
    submitting.value = false
  })
}
</script>

<style lang="scss" scoped>
  page { background: #F4F7FA; }
  .pwd-page { box-sizing: border-box; width: 100%; max-width: 680px; margin: 0 auto; padding: 24rpx 28rpx 48rpx; }

  /* 导航铺满整宽并与页面底色一致 */
  .pwd-page :deep(.app-nav--white) {
    margin: -24rpx -28rpx 24rpx;
    border-bottom: 0;
    background: transparent;
  }

  /* 输入卡片 */
  .pwd-card {
    background: #fff;
    border-radius: 24rpx;
    overflow: hidden;
    box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.06);
  }
  .pwd-item {
    display: flex;
    align-items: center;
    padding: 0 32rpx;
    height: 108rpx;
    border-bottom: 1rpx solid #F2F4F7;
  }
  .pwd-label {
    font-size: 28rpx;
    color: #4A5568;
    width: 160rpx;
    flex-shrink: 0;
  }
  .pwd-input {
    flex: 1;
    min-width: 0;
    font-size: 28rpx;
    color: #1A1D28;
    text-align: right;
  }

  /* 提示 */
  .pwd-tips {
    padding: 28rpx 8rpx;
  }
  .pwd-tips-title {
    font-size: 24rpx;
    color: #9AA3AF;
    display: block;
    margin-bottom: 10rpx;
  }
  .pwd-tips-item {
    font-size: 22rpx;
    color: #B0B7C3;
    display: block;
    line-height: 1.9;
  }

  /* 按钮 */
  .pwd-btn-wrap {
    padding: 20rpx 0;
  }
  .pwd-btn {
    width: 100%;
    height: 88rpx;
    line-height: 88rpx;
    text-align: center;
    background: linear-gradient(135deg, #0B63CE, #4DA8E5);
    color: #fff;
    font-size: 30rpx;
    font-weight: 600;
    border-radius: 44rpx;
    letter-spacing: 4rpx;
  }
  .pwd-btn:active {
    opacity: 0.8;
  }
  @media (min-width: 600px) {
    .pwd-page { padding: 16px 20px 32px; }
    .pwd-card { border-radius: 12px; }
    .pwd-item { height: 54px; padding: 0 16px; }
    .pwd-label { width: 80px; font-size: 14px; }
    .pwd-input { font-size: 14px; }
    .pwd-tips { padding: 14px 4px; }
    .pwd-tips-title { font-size: 12px; margin-bottom: 5px; }
    .pwd-tips-item { font-size: 12px; }
    .pwd-btn-wrap { padding: 10px 0; }
    .pwd-btn { height: 44px; line-height: 44px; font-size: 15px; border-radius: 22px; letter-spacing: 2px; }
  }
</style>
