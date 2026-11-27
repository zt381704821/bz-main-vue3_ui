<template>
  <view v-if="params.url">
    <web-view :webview-styles="webviewStyles" :src="`${params.url}`"></web-view>
  </view>
  <view v-else class="empty">网页地址不可用，请返回重试</view>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

const params = ref({})
const webviewStyles = reactive({
  progress: {
    color: '#0B63CE'
  }
})

onLoad((event) => {
  params.value = event || {}
  if (event && event.title) {
    uni.setNavigationBarTitle({
      title: event.title
    })
  }
})
</script>

<style scoped>
.empty { padding: 80rpx 32rpx; text-align: center; color: #596a7d; }
@media (min-width: 600px) and (max-width: 1023px) { .empty { padding: 40px 16px; } }
</style>
