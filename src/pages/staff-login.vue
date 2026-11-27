<template>
  <view class="staff-login">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <view class="staff-body">
      <text class="staff-title">员工登录</text>
      <text class="staff-intro">使用企业工号登录，办理空间与访客相关业务</text>

      <view class="staff-form">
        <!-- 工号 -->
        <view class="staff-field" :class="{ 'staff-field--focus': usernameFocused }">
          <app-svg class="staff-field-icon" name="user" size="34rpx" tone="muted" />
          <text class="staff-field-label">工号</text>
          <input
            class="staff-input"
            type="text"
            maxlength="32"
            placeholder="请输入工号"
            placeholder-class="staff-placeholder"
            v-model="username"
            @focus="onUsernameFocus"
            @blur="onUsernameBlur"
          />
          <view
            class="staff-clear"
            v-if="usernameFocused && username"
            hover-class="staff-clear--active"
            @tap="clearInput"
          >
            <app-svg name="close" size="22rpx" tone="muted" />
          </view>
        </view>

        <!-- 密码 -->
        <view class="staff-field">
          <app-svg class="staff-field-icon" name="lock" size="34rpx" tone="muted" />
          <text class="staff-field-label">密码</text>
          <input
            v-if="!passwordVisible"
            class="staff-input"
            type="password"
            :password="true"
            maxlength="16"
            placeholder="请输入密码"
            placeholder-class="staff-placeholder"
            v-model="password"
          />
          <input
            v-else
            class="staff-input"
            type="text"
            maxlength="16"
            placeholder="请输入密码"
            placeholder-class="staff-placeholder"
            v-model="password"
          />
          <view class="staff-eye" @tap="togglePasswordVisible">
            <app-svg :name="passwordVisible ? 'eye-off' : 'eye'" size="34rpx" tone="muted" />
          </view>
        </view>
      </view>

      <!-- 协议 -->
      <view class="staff-protocol" @tap="toggleAgreementCheck">
        <view :class="['staff-check', isChecked ? 'staff-check--checked' : '']">
          <app-svg v-if="isChecked" name="check" size="20rpx" tone="white" />
        </view>
        <view class="staff-protocol-text">
          <text class="staff-protocol-normal">我已阅读并同意</text>
          <text class="staff-protocol-link" @tap.stop="userAgreement">《用户服务协议》</text>
          <text class="staff-protocol-normal">和</text>
          <text class="staff-protocol-link" @tap.stop="privacyPolicy">《隐私政策》</text>
        </view>
      </view>

      <!-- 登录按钮 -->
      <view class="staff-submit" hover-class="staff-submit--active" :hover-stay-time="80" @tap="login">
        <text class="staff-submit-text">立即登录</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { useUserStore } from '@/stores/user'
import { hideLoading, showLoading } from '@/composables/use-loading'
import { refreshPendingBadge } from '@/utils/message-badge'

const user = useUserStore()

const username = ref('')
const password = ref('')
const passwordVisible = ref(false)
const isChecked = ref(false)
const usernameFocused = ref(false)
const wxCode = ref('')

onLoad(() => {
  //#ifdef MP-WEIXIN
  getWxCode()
  //#endif
})

function getWxCode() {
  uni.login({
    provider: 'weixin',
    success: (res) => {
      wxCode.value = res.code || ''
    }
  })
}

function onUsernameFocus() {
  usernameFocused.value = true
}

function onUsernameBlur() {
  usernameFocused.value = false
}

function clearInput() {
  username.value = ''
}

function togglePasswordVisible() {
  passwordVisible.value = !passwordVisible.value
}

function toggleAgreementCheck() {
  isChecked.value = !isChecked.value
}

function userAgreement() {
  uni.navigateTo({ url: '/pages/common/textview/index?type=agreement' })
}

function privacyPolicy() {
  uni.navigateTo({ url: '/pages/common/textview/index?type=privacy' })
}

async function login() {
  if (!isChecked.value) {
    uni.showToast({ title: '请先阅读并同意协议', icon: 'none' })
    return
  }
  if (!username.value) {
    uni.showToast({ title: '请输入工号', icon: 'none' })
    return
  }
  if (!password.value) {
    uni.showToast({ title: '请输入密码', icon: 'none' })
    return
  }

  showLoading({ title: '登录中...' })

  // #ifdef MP-WEIXIN
  uni.login({
    provider: 'weixin',
    success: (loginRes) => {
      if (loginRes.code) wxCode.value = loginRes.code
      doStaffLogin()
    },
    fail: () => {
      doStaffLogin()
    }
  })
  // #endif
  // #ifndef MP-WEIXIN
  doStaffLogin()
  // #endif
}

async function doStaffLogin() {
  try {
    const res = await user.loginByStaff({
      username: username.value,
      password: password.value,
      wxCode: wxCode.value
    })
    hideLoading()
    const mustChange = !!(res && res.data && res.data.mustChangePassword)
    if (mustChange) {
      uni.showToast({ title: '首次登录请修改密码', icon: 'none', duration: 1500 })
      setTimeout(() => {
        uni.reLaunch({ url: '/pages/mini-base/pwd/index?force=1' })
      }, 800)
      return
    }
    // 登录成功立即拉取待办消息总数，用于 TabBar 角标（不阻塞跳转）
    refreshPendingBadge()
    uni.showToast({ title: '登录成功', icon: 'success', duration: 1000 })
    setTimeout(() => {
      uni.switchTab({ url: '/pages/work/index' })
    }, 1000)
  } catch (error) {
    hideLoading()
    const msg = (error && (error.msg || error.message)) || (typeof error === 'string' ? error : '') || '登录失败，请检查工号和密码'
    uni.showToast({ title: String(msg), icon: 'none', duration: 2500 })
  }
}
</script>

<style lang="scss" scoped>
.staff-login {
  min-height: 100vh;
  background: linear-gradient(180deg, #FFFFFF 0%, #F7FAFF 58%, #F1F6FE 100%);
  color: #14181F;
}

/* 设计稿中导航与页面同为白底，不显示分隔线 */
.staff-login :deep(.app-nav--white) {
  border-bottom: 0;
}

/* ========== 内容区 ========== */
.staff-body {
  box-sizing: border-box;
  width: 100%;
  max-width: 480px;
  margin: 0 auto;
  padding: 28rpx 48rpx calc(60rpx + env(safe-area-inset-bottom));
}

.staff-title {
  display: block;
  font-size: 48rpx;
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: 1rpx;
}

.staff-intro {
  display: block;
  margin-top: 16rpx;
  color: #6B7A90;
  font-size: 26rpx;
  line-height: 1.5;
}

/* ========== 表单 ========== */
.staff-form {
  display: grid;
  gap: 24rpx;
  margin-top: 56rpx;
}

.staff-field {
  display: flex;
  align-items: center;
  box-sizing: border-box;
  height: 104rpx;
  padding: 0 28rpx;
  border: 2rpx solid #E6EBF3;
  border-radius: 24rpx;
  background: #FFFFFF;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.staff-field--focus {
  border-color: #0B63CE;
  box-shadow: 0 0 0 6rpx rgba(11, 99, 206, 0.08);
}

.staff-field-label {
  flex-shrink: 0;
  margin-left: 16rpx;
  color: #6B7A90;
  font-size: 28rpx;
}

.staff-input {
  flex: 1;
  min-width: 0;
  height: 64rpx;
  margin-left: 24rpx;
  color: #14181F;
  font-size: 30rpx;
}

.staff-placeholder {
  color: #9AA7B8;
  font-size: 28rpx;
}

.staff-clear {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 36rpx;
  height: 36rpx;
  margin-left: 12rpx;
  border-radius: 50%;
  background: #E7ECF5;
}

.staff-clear--active {
  background: #D8E1EF;
}

.staff-eye {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 48rpx;
  height: 48rpx;
  margin-left: 12rpx;
}

/* ========== 协议 ========== */
.staff-protocol {
  display: flex;
  align-items: flex-start;
  margin-top: 36rpx;
}

.staff-check {
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  flex-shrink: 0;
  width: 34rpx;
  height: 34rpx;
  margin-top: 4rpx;
  margin-right: 16rpx;
  border: 2rpx solid #C7D2E1;
  border-radius: 8rpx;
  transition: background-color 0.2s ease, border-color 0.2s ease;
}

.staff-check--checked {
  border-color: #0B63CE;
  background: #0B63CE;
}

.staff-protocol-text {
  flex: 1;
  font-size: 24rpx;
  line-height: 1.6;
}

.staff-protocol-normal {
  color: #6B7A90;
}

.staff-protocol-link {
  color: #0B63CE;
}

/* ========== 登录按钮 ========== */
.staff-submit {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  margin-top: 48rpx;
  border-radius: 20rpx;
  background: #0B63CE;
  box-shadow: 0 8rpx 20rpx rgba(11, 99, 206, 0.18);
  transition: background-color 0.2s ease, transform 0.2s ease;
}

/* 小程序端由 hover-class 触发，H5 端由 :active 触发 */
.staff-submit--active,
.staff-submit:active {
  background: #0A57B7;
  transform: scale(0.995);
}

.staff-submit-text {
  color: #FFFFFF;
  font-size: 32rpx;
  font-weight: 700;
  letter-spacing: 2rpx;
}

/* ========== 宽屏适配 ========== */
@media (min-width: 600px) {
  .staff-body {
    padding: 14px 24px calc(32px + env(safe-area-inset-bottom));
  }
  .staff-title {
    font-size: 24px;
  }
  .staff-intro {
    margin-top: 8px;
    font-size: 13px;
  }
  .staff-form {
    gap: 12px;
    margin-top: 28px;
  }
  .staff-field {
    height: 52px;
    padding: 0 14px;
    border-width: 1px;
    border-radius: 12px;
  }
  .staff-field-label {
    margin-left: 8px;
    font-size: 14px;
  }
  .staff-input {
    height: 32px;
    margin-left: 12px;
    font-size: 15px;
  }
  .staff-placeholder {
    font-size: 14px;
  }
  .staff-field-icon {
    width: 17px !important;
    height: 17px !important;
  }
  .staff-clear {
    width: 18px;
    height: 18px;
    margin-left: 6px;
  }
  .staff-clear :deep(.app-svg) {
    width: 11px !important;
    height: 11px !important;
  }
  .staff-eye {
    width: 24px;
    height: 24px;
    margin-left: 6px;
  }
  .staff-protocol {
    margin-top: 18px;
  }
  .staff-check {
    width: 17px;
    height: 17px;
    margin-top: 2px;
    margin-right: 8px;
    border-width: 1px;
    border-radius: 4px;
  }
  .staff-check :deep(.app-svg) {
    width: 10px !important;
    height: 10px !important;
  }
  .staff-protocol-text {
    font-size: 12px;
  }
  .staff-submit {
    height: 48px;
    margin-top: 24px;
    border-radius: 10px;
  }
  .staff-submit-text {
    font-size: 16px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .staff-field,
  .staff-check,
  .staff-submit {
    transition: none;
  }
}
</style>
