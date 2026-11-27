<template>
  <!-- 导航栏：theme=brand 主色渐变 / theme=white 白底深灰字 -->
  <view
    class="app-nav"
    :class="theme === 'white' ? 'app-nav--white' : 'app-nav--brand'"
    :style="{ paddingTop: statusBarHeight + 'px' }"
  >
    <view class="app-nav__inner">
      <view class="app-nav__side" @tap="onBack">
        <app-svg v-if="showBack" class="app-nav__back-icon" name="chevron-left" size="40rpx" :tone="theme === 'white' ? 'ink' : 'white'" />
        <slot name="left"></slot>
      </view>
      <text class="app-nav__title">{{ title }}</text>
      <view class="app-nav__side app-nav__side--right">
        <slot name="right"></slot>
      </view>
    </view>
  </view>
</template>

<script setup>
/**
 * app-nav-bar 导航栏
 * @property {String} title 标题
 * @property {String} theme brand（主色渐变，默认）| white
 * @property {Boolean} showBack 是否显示返回箭头
 */
import { ref } from 'vue'

const props = defineProps({
  title: { type: String, default: '' },
  theme: { type: String, default: 'brand' },
  showBack: { type: Boolean, default: true }
})

const emit = defineEmits(['back'])

const statusBarHeight = ref(20)
try {
  const sys = uni.getSystemInfoSync()
  statusBarHeight.value = sys.statusBarHeight || 20
} catch (e) {}

function onBack() {
  if (!props.showBack) return
  emit('back')
  try {
    const pages = getCurrentPages()
    const prev = pages[pages.length - 2]
    const prevRoute = prev && prev.route ? ('/' + prev.route) : ''
    const tabRoutes = ['/pages/index', '/pages/work/index', '/pages/mini-base/index']
    if (tabRoutes.indexOf(prevRoute) >= 0) {
      uni.switchTab({ url: prevRoute })
      return
    }
  } catch (e) {}
  uni.navigateBack({ delta: 1 })
}
</script>

<style lang="scss" scoped>
.app-nav { width: 100%; box-sizing: border-box; }

.app-nav--brand { background: linear-gradient(135deg, #0B63CE, #2396D8); }
.app-nav--white { background: #FFFFFF; border-bottom: 1rpx solid #EEF1F5; }

.app-nav__inner {
  position: relative;
  height: 88rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 16rpx;
}

.app-nav__side {
  position: absolute;
  left: 24rpx;
  top: 50%;
  transform: translateY(-50%);
  min-width: 64rpx;
  height: 64rpx;
  display: flex;
  align-items: center;
}
.app-nav__side--right { left: auto; right: 16rpx; justify-content: flex-end; }

.app-nav__title { font-size: 34rpx; font-weight: 700; }
.app-nav--brand .app-nav__title { color: #FFFFFF; }
.app-nav--white .app-nav__title { color: #1A1D28; }

@media (min-width: 600px) {
  .app-nav__inner { height: 44px; padding: 0 8px; }
  .app-nav__side { left: 8px; min-width: 44px; height: 44px; }
  .app-nav__side--right { left: auto; right: 8px; }
  .app-nav__back-icon { width: 20px !important; height: 20px !important; }
  .app-nav__title { font-size: 17px; }
}
</style>
