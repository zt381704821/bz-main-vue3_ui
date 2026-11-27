<template>
  <view class="host-list-page">
    <app-nav-bar theme="white" title="选择被访人" />

    <!-- 搜索框 -->
    <view class="search-wrap">
      <view class="search-box">
        <app-svg name="search" size="30rpx" tone="muted" />
        <input
          class="search-input"
          type="text"
          placeholder="搜索姓名 / 工号 / 手机号"
          placeholder-class="search-placeholder"
          v-model="keyword"
          @input="onSearch"
        />
        <view v-if="keyword" class="search-clear" @tap="onClear"><app-svg name="close" size="28rpx" tone="muted" /></view>
      </view>
    </view>

    <!-- 被访人列表（文档 HostItem：hostId/hostCode/hostName/deptName/phone/approvalMode/regions） -->
    <view class="host-list">
      <view
        class="host-item"
        v-for="item in hostList"
        :key="item.hostId"
        @tap="onSelect(item)"
      >
        <view class="host-item-left">
          <view class="host-avatar">{{ item.hostName ? item.hostName.charAt(0) : '访' }}</view>
          <view class="host-info">
            <text class="host-name">{{ item.hostName }}</text>
            <text class="host-pin">{{ item.hostCode }}<text v-if="item.deptName" class="host-dept"> · {{ item.deptName }}</text></text>
            <text class="host-mobile">{{ item.phone }}</text>
          </view>
        </view>
        <text class="host-arrow">&#8250;</text>
      </view>

      <view v-if="loading && hostList.length === 0" class="host-empty" aria-live="polite"><text>正在加载被访人…</text></view>
      <view v-else-if="loadFailed && hostList.length === 0" class="host-empty" aria-live="polite">
        <text>被访人加载失败，请检查网络后重试</text>
        <view class="host-retry" role="button" @tap="loadHostList(true)">重新加载</view>
      </view>
      <view v-else-if="hostList.length === 0 && !loading" class="host-empty">
        <text>{{ keyword ? '未找到匹配的被访人' : '暂无被访人数据' }}</text>
      </view>
      <view v-if="loadFailed && hostList.length > 0" class="host-retry" role="button" @tap="loadHostList(false)">加载失败，点击重试</view>
      <view v-else-if="loading && hostList.length > 0" class="host-retry">正在加载…</view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad, onReachBottom, onUnload } from '@dcloudio/uni-app'
import { getHosts, wxLoginCode, isStaff } from '@/api/visitor'
import { createLatestRequest } from '@/utils/latest-request'

const HOST_KEY = 'visitor_selected_host'

const keyword = ref('')
const hostList = ref([])
const loading = ref(false)
const loadFailed = ref(false)
const page = ref(0)
const pageSize = 20
const lastPage = ref(false)
let searchTimer = null
const latestRequest = createLatestRequest()

onLoad(() => {
  loadHostList(true)
})

onReachBottom(() => {
  if (!lastPage.value && !loading.value && !loadFailed.value) loadHostList(false)
})

onUnload(() => { if (searchTimer) clearTimeout(searchTimer) })

function onSearch() {
  if (searchTimer) clearTimeout(searchTimer)
  latestRequest.begin()
  hostList.value = []
  page.value = 0
  lastPage.value = false
  loadFailed.value = false
  loading.value = true
  searchTimer = setTimeout(() => {
    loadHostList(true)
  }, 300)
}

function onClear() {
  if (searchTimer) clearTimeout(searchTimer)
  keyword.value = ''
  loadHostList(true)
}

async function loadHostList(reset) {
  if (!reset && loading.value) return
  const requestId = latestRequest.begin()
  const nextPage = reset ? 1 : page.value + 1
  loading.value = true
  loadFailed.value = false
  if (reset) {
    page.value = 0
    hostList.value = []
    lastPage.value = false
  }
  try {
    const opts = {}
    if (!isStaff()) opts.wxCode = await wxLoginCode()
    const res = await getHosts({
      keyword: keyword.value || undefined,
      pageNum: nextPage,
      pageSize
    }, opts)
    if (!latestRequest.isCurrent(requestId)) return
    if (!res || res.code !== 200 || !res.data || !Array.isArray(res.data.list)) throw new Error('Invalid host response')
    const arr = res.data.list
    hostList.value = reset ? arr : hostList.value.concat(arr)
    page.value = nextPage
    lastPage.value = arr.length < pageSize
  } catch (e) {
    if (latestRequest.isCurrent(requestId)) loadFailed.value = true
    // 错误已由请求封装 toast；页面同时保留可重试状态。
  } finally {
    if (latestRequest.isCurrent(requestId)) loading.value = false
  }
}

function onSelect(item) {
  uni.setStorageSync(HOST_KEY, item)
  uni.navigateBack({ delta: 1 })
}
</script>

<style scoped>
.host-list-page {
  min-height: 100vh;
  background: #F4F7FA;
}



/* 搜索框 */
.search-wrap {
  padding: 20rpx 24rpx;
  background: #fff;
}
.search-box {
  display: flex;
  align-items: center;
  background: #F4F7FA;
  border-radius: 40rpx;
  padding: 0 24rpx;
  height: 76rpx;
}
.search-icon {
  font-size: 28rpx;
  margin-right: 12rpx;
  color: #9AA3AF;
}
.search-input {
  flex: 1;
  font-size: 28rpx;
  color: #1A1D28;
  height: 76rpx;
  line-height: 76rpx;
}
.search-placeholder {
  color: #B0B7C3;
  font-size: 26rpx;
}
.search-clear {
  font-size: 28rpx;
  color: #B0B7C3;
  padding: 0 8rpx;
  margin-left: 8rpx;
}

/* 列表 */
.host-list {
  padding: 24rpx 24rpx 48rpx;
}
.host-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-radius: 24rpx;
  padding: 28rpx 24rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.06);
}
.host-item:active {
  background: #F7F9FC;
}
.host-item-left {
  display: flex;
  align-items: center;
}
.host-avatar {
  width: 84rpx;
  height: 84rpx;
  border-radius: 24rpx;
  background: linear-gradient(135deg, #0B63CE, #4DA8E5);
  color: #fff;
  font-size: 32rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 24rpx;
  flex-shrink: 0;
  box-shadow: 0 4rpx 12rpx rgba(11, 99, 206, 0.16);
}
.host-info {
  display: flex;
  flex-direction: column;
}
.host-name {
  font-size: 30rpx;
  font-weight: 600;
  color: #1A1D28;
  margin-bottom: 6rpx;
}
.host-pin {
  font-size: 24rpx;
  color: #9AA3AF;
  margin-bottom: 2rpx;
}
.host-dept {
  color: #B0B7C3;
  font-size: 24rpx;
}
.host-mobile {
  font-size: 22rpx;
  color: #B0B7C3;
}
.host-arrow {
  font-size: 36rpx;
  color: #C4CBD6;
}
.host-empty {
  text-align: center;
  color: #B0B7C3;
  padding-top: 200rpx;
  font-size: 28rpx;
}

.search-wrap { padding: 24rpx; }
.search-box { background: #fff; border: 1rpx solid #e1e7ef; border-radius: 14rpx; box-shadow: none; }
.host-list { margin: 0 24rpx; }
.host-item { background: #fff; border-bottom: 1rpx solid #edf1f5; box-shadow: none; }
.host-avatar { background: #e6f0fd; color: #0b63ce; }

.host-retry { display: inline-flex; justify-content: center; align-items: center; min-height: 88rpx; margin-top: 24rpx; padding: 0 32rpx; color: #0b63ce; border: 1rpx solid #bcd5f3; border-radius: 12rpx; background: #fff; }
.host-item-left, .host-info { min-width: 0; }
.host-info { overflow-wrap: anywhere; }
.host-empty { display: flex; flex-direction: column; align-items: center; }
@media (min-width: 600px) and (max-width: 1023px) {
  .search-wrap { padding: 12px; }
  .search-box { border-radius: 7px; padding: 0 12px; height: 40px; }
  .search-box :deep(.app-svg) { width: 15px !important; height: 15px !important; }
  .search-input { font-size: 14px; height: 38px; line-height: 38px; }
  .search-placeholder { font-size: 13px; }
  .search-clear { padding: 0 4px; margin-left: 4px; }
  .host-list { padding: 12px 12px 24px; margin: 0 12px; }
  .host-item { border-radius: 12px; padding: 14px 12px; margin-bottom: 10px; }
  .host-avatar { width: 42px; height: 42px; border-radius: 12px; font-size: 16px; margin-right: 12px; }
  .host-name { font-size: 15px; margin-bottom: 3px; }
  .host-pin, .host-dept { font-size: 12px; }
  .host-mobile { font-size: 11px; }
  .host-arrow { font-size: 18px; }
  .host-empty { padding-top: 100px; font-size: 14px; }
  .host-retry { min-height: 44px; margin-top: 12px; padding: 0 16px; border-radius: 6px; }
}
</style>
