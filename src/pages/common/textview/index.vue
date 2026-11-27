<template>
  <view>
    <app-nav-bar theme="white" :title="title || '浏览文本'" />

    <view class="view-title view-card">
      <text class="view-card-title">{{ title }}</text>
      <text class="uni-body view-content" selectable="true">{{ content }}</text>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { userAgreementContent, privacyPolicyContent } from '@/utils/protocol'

const title = ref('')
const content = ref('')

onLoad((options) => {
  let nextTitle = (options && options.title) || ''
  let nextContent = (options && options.content) || ''
  if (options && options.type === 'agreement') {
    nextTitle = '用户服务协议'
    nextContent = userAgreementContent
  } else if (options && options.type === 'privacy') {
    nextTitle = '隐私政策'
    nextContent = privacyPolicyContent
  }
  title.value = nextTitle
  content.value = nextContent
  uni.setNavigationBarTitle({
    title: nextTitle
  })
})
</script>

<style scoped>
  page {
    background-color: #F4F7FA;
  }

  .view-card {
    box-sizing: border-box;
    width: calc(100% - 48rpx);
    max-width: 720px;
    margin: 24rpx auto;
    padding: 28rpx;
    background: #ffffff;
    border-radius: 16rpx;
    box-shadow: 0 2rpx 12rpx rgba(17, 45, 78, 0.06);
  }

  .view-card-title {
    display: block;
    font-size: 32rpx;
    font-weight: bold;
    color: #1A1D28;
    margin-bottom: 16rpx;
  }

  .view-title {
    font-weight: bold;
  }

  .view-content {
    font-size: 28rpx;
    padding: 12px 5px 0;
    color: #1A1D28;
    line-height: 1.8;
    font-weight: normal;
    white-space: pre-wrap;
    word-break: break-all;
  }
  @media (min-width: 600px) and (max-width: 1023px) {
    .view-card { width: calc(100% - 24px); margin: 12px auto; padding: 14px; border-radius: 8px; }
    .view-card-title { font-size: 16px; margin-bottom: 8px; }
    .view-content { font-size: 14px; }
  }
</style>
