<template>
  <!-- 卡片：白色卡片底 + 16rpx 圆角 + 轻阴影 -->
  <view class="app-card" :style="customStyle" @tap="emit('click')">
    <view v-if="title" class="app-card__head">
      <view class="app-card__heading">
        <view v-if="icon" class="app-card__icon">
          <app-svg :name="icon" size="32rpx" :tone="iconTone" />
        </view>
        <text class="app-card__title" :class="{ 'app-card__title--with-icon': icon }">{{ title }}</text>
      </view>
      <view class="app-card__extra"><slot name="extra"></slot></view>
    </view>
    <view class="app-card__body" :style="{ padding: padding }">
      <slot></slot>
    </view>
  </view>
</template>

<script setup>
/**
 * app-card 卡片容器
 * @property {String} title 卡片标题（为空则不显示头部）
 * @property {String} padding 内容区内边距，默认 28rpx
 * @property {Boolean} flush 是否去掉外阴影（用于页面整块区域）
 * @property {String} icon 可选 SVG 图标名
 * @property {String} iconTone 图标色调，默认 brand
 */
import { computed } from 'vue'

const props = defineProps({
  title: { type: String, default: '' },
  padding: { type: String, default: '28rpx' },
  flush: { type: Boolean, default: false },
  icon: { type: String, default: '' },
  iconTone: { type: String, default: 'brand' }
})

const emit = defineEmits(['click'])

const customStyle = computed(() => (props.flush ? 'box-shadow: none;' : ''))
</script>

<style lang="scss" scoped>
.app-card {
  background: #FFFFFF;
  border-radius: 16rpx;
  box-shadow: 0 2rpx 12rpx rgba(17, 45, 78, 0.06);
  overflow: hidden;
  box-sizing: border-box;
}

.app-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 28rpx 0;
}

.app-card__heading {
  display: flex;
  align-items: center;
  min-width: 0;
}

.app-card__icon {
  width: 52rpx;
  height: 52rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-right: 14rpx;
  border-radius: 16rpx;
  background: #E6F0FD;
}

.app-card__title {
  font-size: 28rpx;
  font-weight: 700;
  color: #1A1D28;
  padding-left: 16rpx;
  border-left: 6rpx solid #0B63CE;
  line-height: 1.2;
}

.app-card__title--with-icon {
  padding-left: 0;
  border-left: 0;
}

.app-card__extra { flex-shrink: 0; }

.app-card__body { box-sizing: border-box; }
</style>
