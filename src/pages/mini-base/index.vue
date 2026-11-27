<template>
  <view class="mine-page ux-safe-tabbar">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" :show-back="false" />

    <!-- 身份区：点击进入个人信息 -->
    <view class="mine-profile" hover-class="mine-profile--hover" :hover-stay-time="80" @tap="openProfile">
      <view class="mine-avatar-wrap">
        <button class="mine-avatar-btn" @tap.stop="onAvatarTap">
          <image
            class="mine-avatar"
            :src="avatarUrl || '/static/images/mine/avatar-default.png'"
            mode="aspectFill"
          ></image>
        </button>
      </view>

      <view class="mine-user-info">
        <text class="mine-name">{{ userInfo.name || '未登录' }}</text>
        <text v-if="userInfo.pin" class="mine-meta">工号：{{ userInfo.pin }}</text>
        <text v-if="userInfo.deptName || userInfo.deptname" class="mine-meta">
          部门：{{ userInfo.deptName || userInfo.deptname }}
        </text>
      </view>

      <view class="mine-profile-arrow">
        <app-svg name="chevron-right" size="30rpx" tone="muted" />
      </view>
    </view>

    <!-- 菜单列表 -->
    <view class="mine-menu">
      <view class="mine-card" v-for="m in menus" :key="m.key" hover-class="mine-card--hover" :hover-stay-time="80" @tap="onMenuTap(m.key)">
        <app-svg class="mine-card-icon" :name="m.icon" size="40rpx" tone="muted" />
        <text class="mine-card-label">{{ m.label }}</text>
        <app-svg name="chevron-right" size="28rpx" tone="muted" />
      </view>
    </view>

    <!-- 退出登录 -->
    <view class="mine-logout" hover-class="mine-logout--hover" :hover-stay-time="80" @tap="exitLogin">
      <app-svg name="logout" size="32rpx" tone="danger" />
      <text class="mine-logout-text">退出登录</text>
    </view>
  </view>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { useUserStore } from '@/stores/user'
import { syncTabBar } from '@/utils/tabbar'
import { uploadAvatar } from '@/api/auth'
import { hideLoading, showLoading } from '@/composables/use-loading'

const user = useUserStore()

const avatarUrl = ref('')
const userInfo = reactive({
  name: '',
  pin: '',
  deptname: '',
  deptName: ''
})
const menus = ref([
  { key: 'info', label: '个人信息', icon: 'user' },
  { key: 'avatar', label: '修改头像', icon: 'image' },
  { key: 'setting', label: '应用设置', icon: 'setting' },
  { key: 'about', label: '关于 IOE', icon: 'info' }
])

onLoad(() => {
  syncUserInfo()
  applyAvatar()
  loadStaffInfo()
})

onShow(() => {
  syncTabBar(2)
  syncUserInfo()
  applyAvatar()
})

function syncUserInfo() {
  userInfo.name = user.name || user.localname || ''
  userInfo.pin = user.pin || ''
  userInfo.deptname = user.deptname || ''
  userInfo.deptName = user.deptname || ''
}

function applyAvatar() {
  const fromStore = user.avatar || ''
  avatarUrl.value = fromStore || uni.getStorageSync('avatarUrl') || ''
}

async function uploadAvatarFile(filePath) {
  if (!filePath) return
  showLoading({ title: '上传中...', mask: true })
  try {
    const res = await uploadAvatar({ filePath })
    if (!res.fullUrl) throw new Error('头像地址未返回')
    avatarUrl.value = res.fullUrl
    user.setAvatar(res.fullUrl)
    uni.setStorageSync('avatarUrl', res.fullUrl)
    uni.showToast({ title: '头像已更新', icon: 'success' })
  } catch (e) {
    uni.showToast({ title: (e && (e.msg || e.message)) || '头像上传失败', icon: 'none' })
  } finally {
    hideLoading()
  }
}

// 头像入口：统一弹「拍照 / 从相册选择」，不再依赖 open-type="chooseAvatar"
// （该能力要求基础库 ≥ 2.21.2，部分模拟器/账号下点击无响应）
function onAvatarTap() {
  uni.showActionSheet({
    itemList: ['拍照', '从相册选择'],
    success: (res) => {
      const sourceType = res.tapIndex === 0 ? ['camera'] : ['album']
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType,
        success: (image) => {
          const path = image.tempFilePaths && image.tempFilePaths[0]
          if (path) uploadAvatarFile(path)
        }
      })
    }
  })
}

function onMenuTap(key) {
  const actions = {
    info: () => uni.navigateTo({ url: '/pages/mini-base/info/index' }),
    avatar: () => uni.navigateTo({ url: '/pages/mini-base/avatar/index' }),
    setting: () => uni.navigateTo({ url: '/pages/mini-base/setting/index' }),
    about:   () => uni.navigateTo({ url: '/pages/mini-base/about/index' })
  }
  const action = actions[key]
  if (action) action()
}

function openProfile() {
  uni.navigateTo({ url: '/pages/mini-base/info/index' })
}

async function loadStaffInfo() {
  try {
    await user.fetchProfile()
    syncUserInfo()
    if (user.avatar) {
      avatarUrl.value = user.avatar
    }
  } catch (e) {
    /* ignore */
  }
}

function exitLogin() {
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
.mine-page {
  min-height: 100vh;
  background: #F4F7FA;
  box-sizing: border-box;
}

/* ========== 身份区 ========== */
.mine-profile {
  display: flex;
  align-items: center;
  box-sizing: border-box;
  min-height: 180rpx;
  padding: 28rpx 32rpx;
  background: #E6F0FD;
  transition: background-color 0.2s ease;
}

.mine-profile--hover {
  background: #DCEBFB;
}

.mine-avatar-wrap {
  position: relative;
  flex-shrink: 0;
  width: 128rpx;
  height: 128rpx;
}

.mine-avatar-btn {
  width: 128rpx !important;
  height: 128rpx !important;
  margin: 0 !important;
  padding: 0 !important;
  border: 4rpx solid #FFFFFF;
  border-radius: 50%;
  overflow: hidden;
  background: #FFFFFF;
  box-sizing: border-box;
  line-height: 0;
}

.mine-avatar-btn::after {
  border: none;
}

.mine-avatar {
  display: block;
  width: 100%;
  height: 100%;
  border-radius: 50%;
}

.mine-user-info {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
  margin-left: 28rpx;
}

/* 姓名：Display 层级 */
.mine-name {
  font-size: 40rpx;
  font-weight: 700;
  line-height: 1.3;
  color: #1A1D28;
  letter-spacing: 0;
  overflow-wrap: anywhere;
  word-break: break-word;
}

/* 工号 / 部门：正文次级 */
.mine-meta {
  margin-top: 10rpx;
  font-size: 26rpx;
  line-height: 1.4;
  color: #6B7A90;
  overflow-wrap: anywhere;
  word-break: break-word;
}

.mine-profile-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 48rpx;
  height: 48rpx;
  margin-left: 16rpx;
}

/* ========== 菜单 ========== */
.mine-menu {
  margin: 24rpx;
  border-radius: 24rpx;
  background: #FFFFFF;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.05);
}

.mine-card {
  display: flex;
  align-items: center;
  box-sizing: border-box;
  height: 112rpx;
  padding: 0 28rpx;
  transition: background-color 0.2s ease;
}

.mine-card + .mine-card {
  border-top: 1rpx solid #F1F4F8;
}

/* 小程序端由 hover-class 触发，H5 端由 :active 触发 */
.mine-card--hover,
.mine-card:active {
  background: #F7FAFF;
}

.mine-card-icon {
  margin-right: 24rpx;
}

/* 菜单主文案：Body 层级 */
.mine-card-label {
  flex: 1;
  min-width: 0;
  font-size: 28rpx;
  font-weight: 400;
  line-height: 1.4;
  color: #1A1D28;
}

/* ========== 退出 ========== */
.mine-logout {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  margin: 32rpx 24rpx 0;
  border: 2rpx solid rgba(220, 38, 38, 0.32);
  border-radius: 24rpx;
  background: #FFFFFF;
  transition: background-color 0.2s ease;
}

.mine-logout--hover,
.mine-logout:active {
  background: #FEF3F3;
}

.mine-logout-text {
  margin-left: 12rpx;
  font-size: 30rpx;
  font-weight: 600;
  line-height: 1.4;
  color: #DC2626;
  letter-spacing: 0;
}

/* ========== 宽屏适配 ========== */
@media (min-width: 768px) {
  .mine-profile,
  .mine-menu,
  .mine-logout {
    box-sizing: border-box;
    max-width: 720px;
    margin-left: auto;
    margin-right: auto;
  }
}

@media (min-width: 600px) and (max-width: 1023px) {
  .mine-profile {
    min-height: 90px;
    padding: 14px 16px;
  }
  .mine-avatar-wrap,
  .mine-avatar-btn {
    width: 64px !important;
    height: 64px !important;
  }
  .mine-user-info {
    margin-left: 14px;
  }
  .mine-name {
    font-size: 20px;
  }
  .mine-meta {
    margin-top: 5px;
    font-size: 13px;
  }
  .mine-profile-arrow {
    width: 24px;
    height: 24px;
    margin-left: 8px;
  }
  .mine-profile-arrow :deep(.app-svg) {
    width: 15px !important;
    height: 15px !important;
  }
  .mine-menu {
    margin: 12px;
    border-radius: 12px;
  }
  .mine-card {
    height: 56px;
    padding: 0 14px;
  }
  .mine-card-icon {
    width: 20px !important;
    height: 20px !important;
    margin-right: 12px;
  }
  .mine-card-label {
    font-size: 14px;
  }
  .mine-logout {
    height: 48px;
    margin: 16px 12px 0;
    border-radius: 12px;
  }
  .mine-logout :deep(.app-svg) {
    width: 16px !important;
    height: 16px !important;
  }
  .mine-logout-text {
    margin-left: 6px;
    font-size: 15px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .mine-profile,
  .mine-card,
  .mine-logout {
    transition: none;
  }
}
</style>
