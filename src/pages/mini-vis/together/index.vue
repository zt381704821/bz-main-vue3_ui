<template>
  <view class="together-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <!-- 页面标题 -->
    <view class="tg-head">
      <text class="tg-title">同行人</text>
      <text class="tg-desc">添加与您一同来访的人员（可选）</text>
    </view>

    <view class="tg-list">
      <view v-if="personList.length === 0" class="tg-empty">
        <text>暂无同行人员，点击下方添加（选填）</text>
      </view>

      <view v-for="(person, pIdx) in personList" :key="pIdx" class="tg-card" @tap="onCardTap(pIdx)">
        <view class="tg-avatar">
          <image v-if="person.photoUrl" class="tg-avatar-img" :src="person.photoUrl" mode="aspectFill" />
          <app-svg v-else name="user" size="40rpx" />
        </view>
        <view class="tg-info">
          <text class="tg-name">{{ person.visitorName }}</text>
          <text class="tg-sub">{{ subline(person) }}</text>
        </view>
        <view class="tg-del" @tap.stop="onDelete(pIdx)">
          <app-svg name="trash" size="34rpx" tone="muted" />
        </view>
      </view>

      <!-- 添加同行人 -->
      <view class="tg-add-btn" @tap="onAdd">
        <app-svg class="tg-add-icon" name="plus" size="30rpx" />
        <text class="tg-add-btn-text">添加同行人</text>
      </view>
    </view>

    <!-- 底部完成 -->
    <view class="tg-footer">
      <view class="tg-done-btn" @tap="onDone">
        <text class="tg-done-btn-text">完成</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { visitorTypeLabel } from '@/utils/visitor'

const COMPANION_KEY = 'visitor_companions'

const personList = ref([])

onLoad(() => {
  loadList()
})

onShow(() => {
  loadList()
})

function loadList() {
  personList.value = uni.getStorageSync(COMPANION_KEY) || []
}

// 卡片副标题：访客类型 · 企业名称
function subline(person) {
  const parts = []
  if (person.visitorType) {
    const typeLabel = visitorTypeLabel(person.visitorType)
    if (typeLabel && typeLabel !== 'undefined') parts.push(typeLabel)
  }
  if (person.companyName) parts.push(person.companyName)
  return parts.join('·') || '未填写企业信息'
}

function onCardTap(index) {
  uni.navigateTo({ url: '/pages/mini-vis/together-edit/index?index=' + index })
}

function onAdd() {
  uni.navigateTo({ url: '/pages/mini-vis/together-edit/index' })
}

function onDelete(index) {
  const person = personList.value[index]
  uni.showModal({
    title: '提示',
    content: '确定删除同行人 ' + (person ? person.visitorName : '') + ' 吗？',
    success: (res) => {
      if (res.confirm) {
        personList.value.splice(index, 1)
        uni.setStorageSync(COMPANION_KEY, personList.value)
      }
    }
  })
}

function onDone() {
  uni.navigateBack({ delta: 1 })
}
</script>

<style scoped>
.together-page {
  min-height: 100vh;
  background: #F4F7FA;
  padding-bottom: 220rpx;
  box-sizing: border-box;
}

/* ===== 页面标题 ===== */
.tg-head {
  padding: 20rpx 40rpx 0;
}

.tg-title {
  display: block;
  font-size: 48rpx;
  font-weight: 700;
  line-height: 1.35;
  letter-spacing: 1rpx;
  color: #1A1D28;
}

.tg-desc {
  display: block;
  margin-top: 12rpx;
  font-size: 26rpx;
  line-height: 1.5;
  color: #7A869A;
}

/* ===== 列表 ===== */
.tg-list {
  padding: 28rpx 32rpx 0;
}

.tg-empty {
  text-align: center;
  color: #A9B3C4;
  padding: 120rpx 0 40rpx;
  font-size: 26rpx;
}

.tg-card {
  display: flex;
  align-items: center;
  background: #FFFFFF;
  border: 1rpx solid #EEF1F6;
  border-radius: 20rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  transition: transform 0.15s;
}

.tg-card:active {
  transform: scale(0.99);
}

.tg-avatar {
  width: 76rpx;
  height: 76rpx;
  border-radius: 50%;
  background: #D9E9FB;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  overflow: hidden;
}

.tg-avatar-img {
  width: 100%;
  height: 100%;
}

.tg-info {
  flex: 1;
  min-width: 0;
  margin: 0 20rpx;
  display: flex;
  flex-direction: column;
}

.tg-name {
  font-size: 30rpx;
  font-weight: 700;
  line-height: 1.4;
  color: #1A1D28;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.tg-sub {
  margin-top: 6rpx;
  font-size: 24rpx;
  line-height: 1.4;
  color: #8A93A5;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.tg-del {
  flex-shrink: 0;
  width: 64rpx;
  height: 64rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* ===== 添加按钮 ===== */
.tg-add-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  margin-top: 8rpx;
  border: 2rpx dashed #0B63CE;
  border-radius: 16rpx;
  background: #FFFFFF;
}

.tg-add-btn:active {
  background: #F2F7FF;
}

.tg-add-icon {
  margin-right: 10rpx;
}

.tg-add-btn-text {
  font-size: 28rpx;
  font-weight: 600;
  color: #0B63CE;
}

/* ===== 底部完成 ===== */
.tg-footer {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 16rpx 32rpx;
  padding-bottom: calc(16rpx + env(safe-area-inset-bottom));
  background: #F4F7FA;
  z-index: 10;
  box-sizing: border-box;
}

.tg-done-btn {
  height: 94rpx;
  border-radius: 16rpx;
  background: #0B63CE;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(11, 99, 206, 0.24);
}

.tg-done-btn:active {
  background: #0A57B4;
}

.tg-done-btn-text {
  font-size: 32rpx;
  font-weight: 600;
  letter-spacing: 2rpx;
  color: #FFFFFF;
}

@media (min-width: 600px) {
  .tg-head { padding: 10px 20px 0; }
  .tg-title { font-size: 24px; }
  .tg-desc { margin-top: 6px; font-size: 13px; }
  .tg-list { padding: 14px 16px 0; max-width: 720px; margin: 0 auto; box-sizing: border-box; }
  .tg-card { padding: 12px; border-radius: 10px; margin-bottom: 10px; }
  .tg-avatar { width: 38px; height: 38px; }
  .tg-avatar :deep(.app-svg) { width: 20px !important; height: 20px !important; }
  .tg-info { margin: 0 10px; }
  .tg-name { font-size: 15px; }
  .tg-sub { margin-top: 3px; font-size: 12px; }
  .tg-del { width: 32px; height: 32px; }
  .tg-del :deep(.app-svg) { width: 17px !important; height: 17px !important; }
  .tg-add-btn { height: 48px; border-radius: 8px; font-size: 14px; }
  .tg-add-icon { width: 15px !important; height: 15px !important; margin-right: 5px; }
  .tg-add-btn-text { font-size: 14px; }
  .tg-empty { padding: 60px 0 20px; font-size: 13px; }
  .tg-footer { padding: 8px 16px calc(8px + env(safe-area-inset-bottom)); }
  .tg-footer > view { max-width: 720px; margin: 0 auto; }
  .tg-done-btn { height: 47px; border-radius: 8px; }
  .tg-done-btn-text { font-size: 16px; }
}
</style>
