<template>
  <view class="sign-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <!-- 页面标题：与访客预约一致，标题直接落在页面底色上 -->
    <view class="sign-head">
      <text class="sign-title">签到</text>
    </view>

    <!-- 实时时钟 + 日期 -->
    <view class="sign-clock">
      <view class="sign-clock-time">{{ nowTime }}</view>
      <view class="sign-date-row">
        <text class="sign-date-text">{{ dateStr }}</text>
        <text class="sign-week-text">{{ weekStr }}</text>
      </view>
    </view>

    <!-- 当前位置卡片 -->
    <view class="sign-card sign-card--location">
      <view class="sign-location" :class="'is-' + rangeState.kind" @click="refreshLocation">
        <view class="sign-location-head">
          <app-svg class="sign-location-pin" name="pin" size="30rpx" />
          <text class="sign-location-title">当前位置</text>
          <text class="sign-location-refresh">{{ loadingShow ? '定位中…' : '刷新' }}</text>
        </view>
        <view class="sign-location-addr">{{ addressName || (loadingShow ? '正在获取位置…' : '位置暂不可用') }}</view>
        <view class="sign-location-divider"></view>
        <view class="sign-location-distance">
          <text class="sign-distance-label">距离考勤地点：</text>
          <text class="sign-distance-value">{{ distance >= 0 ? distance + ' 米' : '--' }}</text>
        </view>
        <view class="sign-location-range">
          <view v-if="rangeState.kind !== 'pending'" class="sign-range-badge">
            <app-svg :name="rangeState.kind === 'ok' ? 'check' : 'close'" size="18rpx" tone="white" />
          </view>
          <text class="sign-range-text">{{ rangeState.text }}</text>
        </view>
      </view>
    </view>

    <!-- 签到按钮 -->
    <view class="sign-action">
      <view
        v-if="isLocation && !loadingShow"
        class="sign-btn sign-btn-active"
        :class="{ 'sign-btn-press': isPressing }"
        @touchstart="isPressing = true"
        @touchend="isPressing = false; doSignIn()"
        @touchcancel="isPressing = false"
      >
        <app-svg class="sign-btn-icon" name="pin" size="48rpx" tone="white" />
        <text class="sign-btn-label">点击签到</text>
      </view>
      <view v-else class="sign-btn sign-btn-disabled">
        <app-svg class="sign-btn-icon" name="pin" size="48rpx" tone="muted" />
        <text class="sign-btn-label">{{ locationState.action }}</text>
      </view>

      <!-- 超出范围时提示最近的签到点 -->
      <text v-if="!isLocation && !loadingShow && signAddress && signAddress.pointName" class="sign-action-hint">
        请前往签到点 · {{ signAddress.pointName }}
      </text>
    </view>

    <!-- 工作时间 -->
    <text v-if="workTimeText" class="sign-worktime">{{ workTimeText }}</text>

    <!-- 今日打卡记录 -->
    <view class="sign-card sign-records">
      <view class="sign-records-header">
        <text class="sign-records-title">今日签到记录</text>
        <text class="sign-records-count" v-if="attendanceRecord.length > 0">共 {{ attendanceRecord.length }} 次</text>
      </view>
      <view v-if="recordsLoading" class="sign-records-empty"><text class="empty-text">正在加载签到记录…</text></view>
      <view v-else-if="recordsError" class="sign-records-empty">
        <text class="empty-text">签到记录加载失败</text>
        <text class="empty-sub" role="button" @tap="loadTodayRecords">点击重试</text>
      </view>
      <view v-else-if="attendanceRecord.length > 0" class="sign-records-list">
        <view v-for="(item, idx) in attendanceRecord" :key="idx" class="sign-record-item">
          <view class="sign-record-line">
            <view class="sign-record-dot"></view>
            <view class="sign-record-conn" v-if="idx < attendanceRecord.length - 1"></view>
          </view>
          <view class="sign-record-content">
            <text class="sign-record-label">签到打卡</text>
            <text class="sign-record-time">{{ item.time }}</text>
          </view>
          <text class="sign-record-addr">{{ item.address || '' }}</text>
        </view>
      </view>
      <view v-else class="sign-records-empty">
        <app-svg name="clipboard" size="48rpx" tone="muted" />
        <text class="empty-text">暂无签到记录</text>
        <text class="empty-sub">签到后记录将显示在这里</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad, onUnload } from '@dcloudio/uni-app'
import { getSignConfig, doSignIn as submitSignIn, getTodaySignRecords } from '@/api/attendance/sign'
import { getEmployeeId } from '@/utils/common'
import { signLocationState } from '@/utils/sign-location-state'
import { createLatestRequest } from '@/utils/latest-request'
import { calcDistance, isWithinRange } from '@/utils/geo'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const employeeId = computed(() => getEmployeeId(userStore.id))

const nowTime = ref('')
const dateStr = ref('')
const weekStr = ref('')
const isLocation = ref(false)
const isPressing = ref(false)
const addressName = ref('')
const loadingShow = ref(false)
const distance = ref(-1)
const signAddress = ref(null)
const attendanceRecord = ref([])
const recordsLoading = ref(false)
const recordsError = ref(false)
const recordsRequest = createLatestRequest()
let timer = null
const currentLat = ref(null)
const currentLng = ref(null)
const currentPointId = ref(null)
const currentAccuracy = ref(null)

const locationState = computed(() => signLocationState({
  loading: loadingShow.value,
  configured: !!signAddress.value,
  distance: distance.value,
  inRange: isLocation.value
}))

// 卡片内的范围状态：ok 在范围内 / warn 超出范围 / pending 定位中或不可用
const rangeState = computed(() => {
  if (loadingShow.value) return { kind: 'pending', text: locationState.value.status }
  if (!signAddress.value) return { kind: 'pending', text: locationState.value.status }
  if (distance.value < 0) return { kind: 'pending', text: locationState.value.status }
  const range = signAddress.value.validRange || 500
  return isLocation.value
    ? { kind: 'ok', text: '在范围内（≤ ' + range + ' 米）' }
    : { kind: 'warn', text: '超出范围（> ' + range + ' 米）' }
})

// 工作时间取自签到配置；后端未返回则不展示，避免写死班次时间
const workTimeText = computed(() => {
  const cfg = signAddress.value
  if (!cfg) return ''
  if (cfg.workTime) return cfg.workTime
  const start = cfg.workStartTime || cfg.startTime
  const end = cfg.workEndTime || cfg.endTime
  return start && end ? '工作日 ' + start + ' - ' + end : ''
})

onLoad(() => {
  updateDate()
  startClock()
  loadSignConfig()
  loadTodayRecords()
})

onUnload(() => {
  if (timer) clearInterval(timer)
})

function updateDate() {
  const now = new Date()
  const y = now.getFullYear()
  const m = String(now.getMonth() + 1).padStart(2, '0')
  const d = String(now.getDate()).padStart(2, '0')
  dateStr.value = y + '年' + m + '月' + d + '日'
  weekStr.value = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'][now.getDay()]
}

function startClock() {
  updateTime()
  timer = setInterval(() => updateTime(), 1000)
}

function updateTime() {
  const now = new Date()
  const h = String(now.getHours()).padStart(2, '0')
  const m = String(now.getMinutes()).padStart(2, '0')
  const s = String(now.getSeconds()).padStart(2, '0')
  nowTime.value = h + ':' + m + ':' + s
}

function loadSignConfig() {
  loadingShow.value = true
  isLocation.value = false
  distance.value = -1
  currentLat.value = null
  currentLng.value = null
  currentPointId.value = null
  addressName.value = ''
  signAddress.value = null
  getSignConfig({ employeeId: employeeId.value }).then(res => {
    if (res && res.code === 200 && res.data) {
      signAddress.value = res.data.signAddress || null
      if (signAddress.value) getCurrentLocation()
      else loadingShow.value = false
    } else {
      loadingShow.value = false
    }
  }).catch(() => {
    loadingShow.value = false
    uni.showToast({ title: '获取签到配置失败', icon: 'none' })
  })
}

async function loadTodayRecords() {
  const requestId = recordsRequest.begin()
  recordsLoading.value = true
  recordsError.value = false
  attendanceRecord.value = []
  const now = new Date()
  const date = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0')
  try {
    const res = await getTodaySignRecords({ employeeId: employeeId.value, date }, true)
    if (!recordsRequest.isCurrent(requestId)) return
    if (!res || res.code !== 200 || !res.data || !Array.isArray(res.data.list)) throw new Error('Invalid records response')
    attendanceRecord.value = res.data.list
  } catch (e) {
    if (recordsRequest.isCurrent(requestId)) recordsError.value = true
  } finally {
    if (recordsRequest.isCurrent(requestId)) recordsLoading.value = false
  }
}

function getCurrentLocation() {
  uni.getLocation({
    type: 'gcj02',
    success: (res) => {
      const lat = res.latitude
      const lng = res.longitude
      currentLat.value = lat
      currentLng.value = lng
      currentAccuracy.value = res.accuracy || undefined
      currentPointId.value = signAddress.value ? (signAddress.value.pointId || null) : null
      checkLocation(lat, lng)
      if (signAddress.value && signAddress.value.tencentMapKey) {
        reverseGeocoding(lat, lng, signAddress.value.tencentMapKey)
      } else {
        addressName.value = lat.toFixed(6) + ', ' + lng.toFixed(6)
        loadingShow.value = false
      }
    },
    fail: (err) => {
      isLocation.value = false
      distance.value = -1
      currentLat.value = null
      currentLng.value = null
      loadingShow.value = false
      const msg = (err && err.errMsg) || ''
      if (msg.indexOf('auth deny') >= 0 || msg.indexOf('auth denied') >= 0 ||
          msg.indexOf('authorize') >= 0 || msg.indexOf('permission') >= 0) {
        uni.showModal({
          title: '需要位置权限',
          content: '考勤打卡需要获取你的位置，请在设置中允许使用位置信息',
          confirmText: '去设置',
          cancelText: '取消',
          success: (r) => {
            if (r.confirm && uni.openSetting) uni.openSetting()
          }
        })
        return
      }
      uni.showToast({ title: '获取位置失败，请检查手机GPS与网络', icon: 'none' })
    }
  })
}

function checkLocation(lat, lng) {
  if (!signAddress.value) {
    isLocation.value = false
    return
  }
  distance.value = calcDistance(lat, lng, signAddress.value.latitude, signAddress.value.longitude)
  isLocation.value = isWithinRange(lat, lng, signAddress.value)
}

function reverseGeocoding(lat, lng, key) {
  const url = 'https://apis.map.qq.com/ws/geocoder/v1/?location=' + lat + ',' + lng + '&key=' + key + '&get_poi=0'
  uni.request({
    url: url,
    success: (res) => {
      if (res.statusCode === 200 && res.data.status === 0) {
        addressName.value = res.data.result.address || (lat.toFixed(6) + ', ' + lng.toFixed(6))
      } else {
        addressName.value = lat.toFixed(6) + ', ' + lng.toFixed(6)
      }
      loadingShow.value = false
    },
    fail: () => {
      addressName.value = lat.toFixed(6) + ', ' + lng.toFixed(6)
      loadingShow.value = false
    }
  })
}

function doSignIn() {
  if (loadingShow.value) return
  if (!isLocation.value) {
    uni.showToast({ title: '未到签到位置', icon: 'none' })
    return
  }
  const payload = {
    employeeId: employeeId.value,
    latitude: currentLat.value,
    longitude: currentLng.value
  }
  if (addressName.value) payload.address = addressName.value
  if (currentPointId.value !== null && currentPointId.value !== undefined) payload.pointId = currentPointId.value
  if (currentAccuracy.value) payload.accuracy = currentAccuracy.value
  loadingShow.value = true
  submitSignIn(payload).then(res => {
    loadingShow.value = false
    if (res && res.code === 200) {
      uni.showToast({ title: '签到成功', icon: 'success' })
      loadTodayRecords()
    } else {
      uni.showToast({ title: res.msg || '签到失败', icon: 'none' })
    }
  }).catch(() => {
    loadingShow.value = false
    uni.showToast({ title: '签到失败', icon: 'none' })
  })
}

function refreshLocation() {
  if (loadingShow.value) return
  loadSignConfig()
}


</script>

<style lang="scss" scoped>
page { background-color: #F4F7FA; }

.sign-page {
  min-height: 100vh;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  padding-bottom: 48rpx;
  background: #F4F7FA;
}

/* 导航与页面同底，去掉导航分割线（与访客预约一致） */
.sign-page :deep(.app-nav--white) {
  border-bottom: 0;
}

/* ===== 页面标题 ===== */
.sign-head {
  width: 100%;
  padding: 20rpx 40rpx 0;
  box-sizing: border-box;
}

.sign-title {
  display: block;
  text-align: center;
  font-size: 48rpx;
  font-weight: 700;
  line-height: 1.35;
  letter-spacing: 1rpx;
  color: #1A1D28;
}

/* ===== 时钟与日期 ===== */
.sign-clock {
  width: 100%;
  padding: 40rpx 40rpx 0;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.sign-clock-time {
  font-size: 80rpx;
  font-weight: 700;
  line-height: 1.1;
  color: #14161F;
  letter-spacing: 1rpx;
  font-variant-numeric: tabular-nums;
}

.sign-date-row {
  display: flex;
  align-items: center;
  margin-top: 20rpx;
}

.sign-date-text,
.sign-week-text {
  font-size: 32rpx;
  color: #8A93A5;
  letter-spacing: 0.5rpx;
}

.sign-week-text {
  margin-left: 24rpx;
}

/* ===== 当前位置卡片 ===== */
.sign-card {
  width: 100%;
  padding: 0 40rpx;
  box-sizing: border-box;
  margin-bottom: 20rpx;
}

.sign-card--location {
  margin-top: 140rpx;
}

.sign-location-head {
  display: flex;
  align-items: center;
}

.sign-location-pin {
  margin-right: 10rpx;
}

.sign-location-title {
  font-size: 28rpx;
  font-weight: 600;
  color: #0B63CE;
}

.sign-location-refresh {
  margin-left: auto;
  padding: 8rpx 0 8rpx 24rpx;
  font-size: 28rpx;
  font-weight: 600;
  color: #0B63CE;
}

.sign-location-addr {
  margin-top: 16rpx;
  font-size: 32rpx;
  font-weight: 700;
  line-height: 1.45;
  color: #14161F;
  overflow-wrap: anywhere;
}

.sign-location-divider {
  height: 1rpx;
  background: #EFF2F7;
  margin: 24rpx 0 20rpx;
}

.sign-location-distance {
  display: flex;
  align-items: baseline;
}

.sign-distance-label {
  font-size: 28rpx;
  color: #8A93A5;
}

.sign-distance-value {
  font-size: 28rpx;
  font-weight: 700;
  color: #14161F;
}

.sign-location-range {
  display: flex;
  align-items: center;
  margin-top: 14rpx;
}

.sign-range-badge {
  width: 28rpx;
  height: 28rpx;
  border-radius: 50%;
  margin-right: 10rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.sign-range-text {
  font-size: 28rpx;
  line-height: 1.4;
  flex: 1;
  min-width: 0;
}

.sign-location.is-ok .sign-range-badge { background: #22A45D; }
.sign-location.is-ok .sign-range-text { color: #22A45D; }
.sign-location.is-warn .sign-range-badge { background: #F08A24; }
.sign-location.is-warn .sign-range-text { color: #F08A24; }
.sign-location.is-pending .sign-range-text { color: #7C879C; }

/* 卡片实体面 */
.sign-location,
.sign-records-list,
.sign-records-empty {
  background: #FFFFFF;
}

/* ===== 签到按钮 ===== */
.sign-action {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 130rpx 40rpx 0;
  box-sizing: border-box;
  width: 100%;
}

.sign-btn {
  width: 260rpx;
  height: 260rpx;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  transition: transform 0.15s;
}

.sign-btn-active {
  background: linear-gradient(160deg, #2A86E8 0%, #1668D6 100%);
  box-shadow: 0 16rpx 36rpx rgba(22, 104, 214, 0.28);
}

.sign-btn-press {
  transform: scale(0.96);
}

.sign-btn-disabled {
  background: #E8ECF3;
  box-shadow: none;
}

.sign-btn-icon {
  margin-bottom: 16rpx;
}

.sign-btn-label {
  font-size: 38rpx;
  font-weight: 700;
  color: #FFFFFF;
  letter-spacing: 2rpx;
}

.sign-btn-disabled .sign-btn-label {
  color: #98A2B3;
  font-weight: 600;
  font-size: 26rpx;
}

.sign-action-hint {
  margin-top: 24rpx;
  font-size: 24rpx;
  color: #8A93A5;
}

/* ===== 工作时间 ===== */
.sign-worktime {
  align-self: center;
  margin-top: 150rpx;
  font-size: 24rpx;
  color: #9AA3B5;
  letter-spacing: 1rpx;
  text-align: center;
}

/* ===== 签到记录 ===== */
.sign-records {
  margin-top: 56rpx;
}

.sign-records-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 8rpx 16rpx;
}

.sign-records-title {
  font-size: 28rpx;
  font-weight: 700;
  color: #14161F;
}

.sign-records-count {
  font-size: 22rpx;
  font-weight: 600;
  color: #0B63CE;
  background: rgba(11, 99, 206, 0.08);
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
}

.sign-records-list {
  border-radius: 24rpx;
  padding: 8rpx 28rpx;
  border: 1rpx solid #EFF2F7;
}

.sign-record-item {
  display: flex;
  align-items: flex-start;
  padding: 22rpx 0;
}

.sign-record-line {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-right: 20rpx;
  padding-top: 6rpx;
}

.sign-record-dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  background: #0B63CE;
  flex-shrink: 0;
}

.sign-record-conn {
  width: 2rpx;
  flex: 1;
  min-height: 32rpx;
  background: #E8ECF3;
  margin-top: 6rpx;
}

.sign-record-content {
  flex: 1;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.sign-record-label {
  font-size: 26rpx;
  color: #4A5568;
}

.sign-record-time {
  font-size: 28rpx;
  font-weight: 600;
  color: #14161F;
}

.sign-record-addr {
  font-size: 22rpx;
  color: #98A2B3;
  max-width: 200rpx;
  text-align: right;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  margin-left: 12rpx;
  padding-top: 6rpx;
}

.sign-records-empty {
  border-radius: 24rpx;
  border: 1rpx solid #EFF2F7;
  padding: 64rpx 0;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.empty-text { font-size: 26rpx; color: #7C879C; }
.empty-sub { font-size: 22rpx; color: #A9B3C4; margin-top: 8rpx; }

/* 位置卡片：实体白卡 + 极轻描边 */
.sign-location {
  border-radius: 24rpx;
  border: 1rpx solid #EFF2F7;
  padding: 32rpx;
  box-shadow: 0 6rpx 24rpx rgba(17, 45, 78, 0.04);
}

@media (min-width: 600px) {
  .sign-page { max-width: 720px; margin: 0 auto; padding-bottom: 24px; }
  .sign-head { padding: 10px 20px 0; }
  .sign-title { font-size: 24px; }
  .sign-clock { padding: 20px 20px 0; }
  .sign-clock-time { font-size: 40px; letter-spacing: 0.5px; }
  .sign-date-row { margin-top: 8px; }
  .sign-date-text, .sign-week-text { font-size: 16px; }
  .sign-week-text { margin-left: 12px; }
  .sign-card { padding: 0 20px; margin-bottom: 10px; }
  .sign-card--location { margin-top: 70px; }
  .sign-location { padding: 16px; border-radius: 12px; }
  .sign-location-pin { width: 15px !important; height: 15px !important; margin-right: 5px; }
  .sign-location-title, .sign-location-refresh, .sign-distance-label, .sign-distance-value, .sign-range-text { font-size: 14px; }
  .sign-location-addr { font-size: 16px; margin-top: 8px; }
  .sign-location-divider { margin: 12px 0 10px; }
  .sign-location-range { margin-top: 7px; }
  .sign-range-badge { width: 14px; height: 14px; margin-right: 5px; }
  .sign-range-badge :deep(.app-svg) { width: 8px !important; height: 8px !important; }
  .sign-action { padding: 65px 20px 0; }
  .sign-btn { width: 130px; height: 130px; }
  .sign-btn-icon { width: 24px !important; height: 24px !important; margin-bottom: 8px; }
  .sign-btn-label { font-size: 19px; letter-spacing: 1px; }
  .sign-btn-disabled .sign-btn-label { font-size: 13px; }
  .sign-action-hint { margin-top: 12px; font-size: 12px; }
  .sign-worktime { margin-top: 75px; font-size: 12px; }
  .sign-records { margin-top: 30px; }
  .sign-records-header { padding: 0 4px 8px; }
  .sign-records-title { font-size: 14px; }
  .sign-records-count { font-size: 11px; }
  .sign-records-list { padding: 4px 14px; border-radius: 12px; }
  .sign-record-item { padding: 11px 0; }
  .sign-record-label { font-size: 13px; }
  .sign-record-time { font-size: 14px; }
  .sign-record-addr { font-size: 11px; max-width: 100px; }
  .sign-records-empty { padding: 32px 0; border-radius: 12px; }
  .empty-text { font-size: 13px; }
  .empty-sub { font-size: 11px; margin-top: 4px; }
}

@media (prefers-reduced-motion: reduce) {
  .sign-btn { transition: none; }
}
</style>
