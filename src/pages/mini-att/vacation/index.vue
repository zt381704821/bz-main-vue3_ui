<template>
  <view class="vacation-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <!-- 页面标题：与访客预约/签到/我的考勤一致 -->
    <view class="vacation-head">
      <text class="vacation-head-title">假期结余</text>
    </view>

    <view class="vacation-body">
      <view v-if="loading" class="vacation-message">正在加载假期结余…</view>
      <view v-else-if="loadFailed" class="vacation-message">
        <text>假期结余加载失败，请检查网络后重试</text>
        <view class="vacation-retry" role="button" @tap="loadVacation">重新加载</view>
      </view>
      <template v-else-if="vacation">
      <view class="vacation-summary">
        <view class="vacation-summary-item">
          <text class="vacation-summary-label">剩余假期</text>
          <view class="vacation-summary-value vacation-summary-value--primary">{{ displayValue(vacation.lessDay) }}<text class="vacation-summary-unit">{{ vacation.timeUnitName || '天' }}</text></view>
        </view>
        <view class="vacation-summary-item">
          <text class="vacation-summary-label">总假期</text>
          <view class="vacation-summary-value">{{ displayValue(vacation.total) }}<text class="vacation-summary-unit">{{ vacation.timeUnitName || '天' }}</text></view>
        </view>
        <view class="vacation-summary-item">
          <text class="vacation-summary-label">已使用</text>
          <view class="vacation-summary-value">{{ displayValue(vacation.useDay) }}<text class="vacation-summary-unit">{{ vacation.timeUnitName || '天' }}</text></view>
        </view>
        <view class="vacation-summary-item">
          <text class="vacation-summary-label">待审批</text>
          <view class="vacation-summary-value">{{ displayValue(vacation.approvedDay) }}<text class="vacation-summary-unit">{{ vacation.timeUnitName || '天' }}</text></view>
        </view>
      </view>
      <view class="vacation-section-title">各类假期结余</view>
      <view v-if="items.length === 0" class="vacation-empty">暂无假期明细</view>
      <view v-else class="vacation-list">
        <view v-for="(it, i) in items" :key="it.leaveTypeId || i" class="vacation-item">
          <app-svg name="calendar" size="44rpx" />
          <view class="vacation-item-body">
            <view class="vacation-item-top">
              <text class="vacation-item-name">{{ it.leaveTypeName || '未命名假期' }}</text>
              <text class="vacation-item-remaining">剩余 {{ displayValue(it.lessDay) }} {{ it.timeUnitName || vacation.timeUnitName || '天' }}</text>
            </view>
            <view class="vacation-item-bottom">
              <text v-if="it.useDay !== undefined && it.useDay !== null">已使用 {{ displayValue(it.useDay) }} {{ it.timeUnitName || vacation.timeUnitName || '天' }}</text>
              <text v-if="it.total !== undefined && it.total !== null">总计 {{ displayValue(it.total) }} {{ it.timeUnitName || vacation.timeUnitName || '天' }}</text>
            </view>
          </view>
        </view>
      </view>
      </template>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getVacation } from '@/api/attendance/myAtt'
import { getEmployeeId } from '@/utils/common'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const employeeId = computed(() => getEmployeeId(userStore.id))

const vacation = ref(null)
const loading = ref(false)
const loadFailed = ref(false)
const items = ref([])

onLoad(() => {
  loadVacation()
})

function displayValue(value) {
  return value === null || value === undefined || value === '' ? '--' : value
}

async function loadVacation() {
  if (loading.value) return
  loading.value = true
  loadFailed.value = false
  try {
    const res = await getVacation({ employeeId: employeeId.value })
    if (!res || res.code !== 200 || !res.data) throw new Error('假期结余数据不可用')
    vacation.value = res.data
    items.value = res.data.items || []
  } catch (error) {
    vacation.value = null
    items.value = []
    loadFailed.value = true
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.vacation-page { min-height: 100vh; background: #f4f7fa; }
/* ===== 页面标题 ===== */
.vacation-head { padding: 16rpx 40rpx 6rpx; }
.vacation-head-title { display: block; text-align: center; font-size: 48rpx; font-weight: 700; line-height: 1.35; letter-spacing: 1rpx; color: #1A1D28; }
.vacation-body { box-sizing: border-box; width: 100%; max-width: 720px; margin: 0 auto; padding: 24rpx 40rpx 48rpx; }
.vacation-summary { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); padding: 34rpx 0; background: #fff; border: 1rpx solid #EFF2F7; border-radius: 20rpx; }
.vacation-summary-item { min-width: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14rpx; border-right: 1rpx solid #EFF2F7; }
.vacation-summary-item:last-child { border-right: none; }
.vacation-summary-label { font-size: 24rpx; color: #7A869A; line-height: 1.4; }
.vacation-summary-value { font-size: 40rpx; color: #1A1D28; font-weight: 700; line-height: 1.2; word-break: break-all; text-align: center; }
.vacation-summary-value--primary { color: #0B63CE; }
.vacation-summary-unit { margin-left: 6rpx; font-size: 22rpx; font-weight: 500; }
.vacation-section-title { margin: 40rpx 4rpx 22rpx; color: #172236; font-size: 30rpx; font-weight: 700; }
.vacation-list { overflow: hidden; background: #fff; border: 1rpx solid #EFF2F7; border-radius: 20rpx; }
.vacation-item { display: flex; align-items: center; gap: 20rpx; min-height: 112rpx; box-sizing: border-box; padding: 18rpx 22rpx; border-bottom: 1rpx solid #e9eef4; }
.vacation-item:last-child { border-bottom: none; }
.vacation-item-body { min-width: 0; flex: 1; }
.vacation-item-top, .vacation-item-bottom { display: flex; justify-content: space-between; align-items: baseline; gap: 10rpx; }
.vacation-item-name, .vacation-item-remaining { font-size: 26rpx; color: #172236; font-weight: 600; overflow-wrap: anywhere; }
.vacation-item-bottom { margin-top: 8rpx; font-size: 21rpx; color: #657287; }
.vacation-empty { padding: 44rpx 24rpx; text-align: center; color: #657287; background: #fff; border: 1rpx solid #EFF2F7; border-radius: 20rpx; font-size: 26rpx; }
.vacation-message { padding: 100rpx 24rpx; text-align: center; color: #596a7d; font-size: 28rpx; }
.vacation-retry { display: flex; align-items: center; justify-content: center; min-height: 88rpx; margin: 24rpx auto 0; max-width: 240rpx; border: 1rpx solid #bcd5f3; border-radius: 12rpx; color: #0b63ce; background: #fff; }
@media (min-width: 600px) {
  .vacation-head { padding: 8px 20px 3px; }
  .vacation-head-title { font-size: 24px; }
  .vacation-body { padding: 12px 20px 32px; }
  .vacation-summary { padding: 17px 0; border-radius: 10px; }
  .vacation-summary-item { gap: 7px; }
  .vacation-summary-label { font-size: 12px; }
  .vacation-summary-value { font-size: 20px; }
  .vacation-summary-unit { font-size: 11px; }
  .vacation-section-title { margin: 20px 2px 11px; font-size: 15px; }
  .vacation-item { min-height: 56px; padding: 9px 11px; gap: 10px; }
  .vacation-item-name, .vacation-item-remaining { font-size: 13px; }
  .vacation-item-bottom { margin-top: 4px; font-size: 11px; }
}
</style>
