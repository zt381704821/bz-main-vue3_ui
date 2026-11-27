<template>
  <image class="app-svg" :src="src" :style="{ width: size, height: size }" mode="aspectFit" />
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  name: { type: String, required: true },
  size: { type: String, default: '40rpx' },
  tone: { type: String, default: 'brand' }
})

const src = computed(() => {
  if (props.tone === 'brand' && props.name === 'leave') return '/static/icons/brand/leave-generated-96.webp'
  if (props.tone === 'brand' && props.name === 'plus') return '/static/icons/brand/plus-generated-96.webp'
  if (props.tone === 'brand' && props.name === 'shield') return '/static/icons/brand/shield-generated-v2.webp'
  if (props.tone === 'brand' && props.name === 'chevron-left') return '/static/icons/brand/chevron-left-generated-96.webp'
  if (props.tone === 'muted' && props.name === 'chevron-right') return '/static/icons/muted/chevron-right-generated-v2.webp'
  if (props.tone === 'brand' && props.name === 'route') return '/static/icons/brand/route-generated-96.webp'
  if (props.tone === 'brand' && props.name === 'swap') return '/static/icons/brand/swap-generated-96.webp'
  if (props.tone === 'brand' && props.name === 'clock-refresh') return '/static/icons/brand/clock-refresh-generated-96.webp'
  if (props.tone === 'brand' && props.name === 'briefcase') return '/static/icons/brand/briefcase-generated-96.webp'
  if (props.tone === 'brand' && props.name === 'clock-plus') return '/static/icons/brand/clock-plus-generated-96.webp'
  if (props.tone === 'brand' && props.name === 'users-filled') return '/static/icons/brand/users-filled.png'
  if (props.tone === 'brand' && props.name === 'clock') return '/static/icons/brand/clock.png'
  return `/static/icons/${props.tone}/${props.name}.svg`
})
</script>

<style scoped>
.app-svg {
  display: block;
  flex-shrink: 0;
}
</style>
