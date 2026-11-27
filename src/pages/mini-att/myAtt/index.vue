<template>
  <view class="myatt-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <!-- 页面标题：与访客预约/签到一致，标题落在页面底色上 -->
    <view class="att-head">
      <text class="att-head-title">我的考勤</text>
    </view>

    <!-- Tab 切换 -->
    <view class="att-tabs">
      <view class="att-tab" :class="{ active: activeTab === 0 }" @click="activeTab = 0">
        <text class="att-tab-text">考勤视图</text>
      </view>
      <view class="att-tab" :class="{ active: activeTab === 1 }" @click="activeTab = 1">
        <text class="att-tab-text">考勤统计</text>
      </view>
    </view>

    <!-- ==================== Tab 0：考勤视图 ==================== -->
    <view v-if="activeTab === 0" class="att-view-tab">
      <!-- 月份切换 -->
      <view class="att-month-bar">
        <view class="att-month-arrow" @click="prevMonth">
          <app-svg name="chevron-left" size="32rpx" tone="ink" />
        </view>
        <text class="att-month-text">{{ currentYear }}年{{ monthText }}月</text>
        <view class="att-month-arrow" @click="nextMonth">
          <app-svg name="chevron-right" size="32rpx" tone="ink" />
        </view>
      </view>

      <!-- 日历表 -->
      <view class="att-calendar">
        <!-- 星期头 -->
        <view class="att-calendar-week">
          <view v-for="w in weekHeaders" :key="w" class="att-week-item">{{ w }}</view>
        </view>
        <!-- 日期格子（直接用 grid 7 列布局，避免 flex-wrap 兼容问题） -->
        <view v-if="calendarLoading" class="att-calendar-state">正在加载考勤日历…</view>
        <view v-else-if="calendarError" class="att-calendar-state">
          <text>考勤日历加载失败</text>
          <view class="att-calendar-retry" role="button" @tap="loadCalendar">重新加载</view>
        </view>
        <view v-else-if="calendarDays.length === 0" class="att-calendar-state">暂无考勤日历数据</view>
        <view v-else class="att-calendar-grid">
          <view
            v-for="(item, idx) in calendarDays"
            :key="idx"
            class="att-day-cell"
            :class="{
              'day-other': !item.currentMonth,
              'day-selected': item.date === selectedDate,
              'day-today': item.isToday
            }"
            @click="selectDate(item)"
          >
            <view class="att-day-num">{{ item.day }}</view>
            <view class="att-day-dot" :class="dotClass(item)"></view>
          </view>
        </view>
      </view>

      <!-- 状态图例 -->
      <view class="att-legend">
        <view v-for="lg in legendItems" :key="lg.key" class="att-legend-item">
          <view class="att-legend-dot" :class="lg.key"></view>
          <text class="att-legend-text">{{ lg.label }}</text>
        </view>
      </view>

      <!-- 选中日详情 -->
      <view class="att-detail">
        <view class="att-detail-head">
          <view class="att-detail-title-wrap">
            <text class="att-detail-title">{{ detailTitle }}</text>
            <text v-if="currentShift" class="att-detail-shift">{{ currentShift }}</text>
          </view>
          <text class="att-detail-status" :class="'st-' + (currentStatus || 'none')">{{ detailStatusText }}</text>
        </view>

        <view v-if="signRecords.length > 0" class="att-detail-list">
          <view v-for="(rec, ri) in signRecords" :key="ri" class="att-detail-row">
            <app-svg
              class="att-detail-icon"
              :name="rec.type === 'signIn' ? 'sun' : 'moon'"
              size="34rpx"
            />
            <text class="att-detail-label">{{ rec.type === 'signIn' ? '上班' : '下班' }}</text>
            <text class="att-detail-time">{{ formatShortTime(rec.time) }}（{{ recordStatusText(rec) }}）</text>
            <text v-if="rec.address" class="att-detail-addr">{{ rec.address }}</text>
          </view>
        </view>
        <view v-else class="att-detail-empty">
          {{ recordsLoading ? '正在加载打卡记录…' : recordsError ? '打卡记录加载失败' : recordsLoaded ? '该日期无打卡记录' : '请选择日期查看打卡记录' }}
        </view>

        <view class="att-detail-foot">
          <text class="att-foot-label">本月补签</text>
          <text class="att-foot-num">{{ patchCount === null ? '--' : patchCount }}</text>
          <text v-if="patchLimit" class="att-foot-limit">/{{ patchLimit }}</text>
          <text class="att-foot-unit">次</text>
        </view>
      </view>

      <!-- 异常事项 -->
      <view v-if="exceptions.length > 0" class="att-exception-section">
        <view class="att-section-title">异常事项</view>
        <view v-for="(ex, i) in exceptions" :key="i" class="att-exception-item">
          <text class="att-exception-type">{{ ex.typeName }}</text>
          <text class="att-exception-content">{{ ex.content }}</text>
        </view>
      </view>
    </view>

    <!-- ==================== Tab 1：考勤统计 ==================== -->
    <view v-if="activeTab === 1" class="att-stats-tab">
      <!-- 月份选择 -->
      <view class="att-month-bar">
        <view class="att-month-arrow" @click="prevStatsMonth"><app-svg name="chevron-left" size="32rpx" /></view>
        <text class="att-month-text">{{ statsYear }}年{{ statsMonth }}月</text>
        <view class="att-month-arrow" @click="nextStatsMonth"><app-svg name="chevron-right" size="32rpx" /></view>
      </view>

      <!-- 统计表：返回什么就显示什么（items 由后端返回） -->
      <view class="att-stats-table">
        <view class="att-stats-group">
          <view class="att-stats-group-title">统计</view>
          <view v-if="statsLoading" class="att-stats-empty">正在加载统计数据…</view>
          <view v-else-if="statsError" class="att-stats-empty">
            <text>统计数据加载失败</text>
            <view class="att-calendar-retry" role="button" @tap="loadStats">重新加载</view>
          </view>
          <view v-else-if="statsItems.length === 0" class="att-stats-empty">暂无统计数据</view>
          <view v-for="(it, i) in statsItems" :key="it.key || i" class="att-stats-row">
            <view class="att-stats-dot" :class="'dot' + (i % 6)"></view>
            <text class="att-stats-label">{{ it.label }}</text>
            <text class="att-stats-value">{{ it.value ?? '--' }}{{ it.unit || '' }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getEmployeeId } from '@/utils/common'
import { getAttendanceCalendar, getAttendanceStats, getPatchCount } from '@/api/attendance/myAtt'
import { getTodaySignRecords } from '@/api/attendance/sign'
import { useUserStore } from '@/stores/user'
import { createLatestRequest } from '@/utils/latest-request'
import { attendanceStatsItems } from '@/utils/attendance-stats'

const userStore = useUserStore()
const employeeId = computed(() => getEmployeeId(userStore.id))

const now = new Date()
const todayStr = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`

const activeTab = ref(0)
const currentYear = ref(now.getFullYear())
const currentMonth = ref(now.getMonth() + 1)
const selectedDate = ref(todayStr)
const currentRecord = ref(null)
const currentShift = ref('')
const exceptions = ref([])
const signRecords = ref([])
const calendarDays = ref([])
const calendarLoading = ref(false)
const calendarError = ref(false)
const recordsLoading = ref(false)
const recordsError = ref(false)
const recordsLoaded = ref(false)
const latestCalendar = createLatestRequest()
const latestRecords = createLatestRequest()
const latestPatch = createLatestRequest()
const patchCount = ref(null)
const patchLimit = ref(null)
const weekHeaders = ['日', '一', '二', '三', '四', '五', '六']
const statusTextMap = { normal: '正常', late: '迟到', early: '早退', absent: '缺卡', weekend: '休息', holiday: '休假', none: '—' }
const legendItems = [
  { key: 'is-normal', label: '正常' },
  { key: 'is-late', label: '迟到' },
  { key: 'is-early', label: '早退' },
  { key: 'is-absent', label: '缺卡' },
  { key: 'is-rest', label: '休息' }
]
const currentStatus = ref('')
const statsYear = ref(now.getFullYear())
const statsMonth = ref(now.getMonth() + 1)
const statsItems = ref([])
const statsLoading = ref(false)
const statsError = ref(false)
const latestStats = createLatestRequest()

const monthText = computed(() => String(currentMonth.value).padStart(2, '0'))
const detailStatusText = computed(() => statusTextMap[currentStatus.value] || '—')
const detailTitle = computed(() => {
  const parts = String(selectedDate.value).split('-')
  if (parts.length !== 3) return ''
  const [y, m, d] = parts.map(Number)
  if (!y || !m || !d) return ''
  const week = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'][new Date(y, m - 1, d).getDay()]
  return m + '月' + d + '日（' + week + '）考勤'
})

onLoad(() => {
  const d = new Date()
  currentYear.value = d.getFullYear()
  currentMonth.value = d.getMonth() + 1
  statsYear.value = currentYear.value
  statsMonth.value = currentMonth.value
  loadCalendar()
  loadStats()
  loadPatchCount()
})

async function loadCalendar() {
  const requestId = latestCalendar.begin()
  latestRecords.begin()
  recordsLoading.value = false
  recordsError.value = false
  currentShift.value = ''
  currentStatus.value = ''
  calendarLoading.value = true
  calendarError.value = false
  calendarDays.value = []
  signRecords.value = []
  recordsLoaded.value = false
  try {
    const res = await getAttendanceCalendar({ year: currentYear.value, month: currentMonth.value, employeeId: employeeId.value })
    if (!latestCalendar.isCurrent(requestId)) return
    if (!res || res.code !== 200 || !res.data) throw new Error('考勤日历不可用')
    const list = res.data.calendarDays || res.data.list || []
    if (!Array.isArray(list)) throw new Error('考勤日历格式无效')
    calendarDays.value = list
    if (!list.some(d => d.date === selectedDate.value)) {
      const firstDay = list.find(d => d.currentMonth)
      selectedDate.value = firstDay?.date || ''
    }
    currentRecord.value = null
    exceptions.value = []
    const target = list.find(d => d.date === selectedDate.value)
    if (target) {
      currentRecord.value = target.record || null
      exceptions.value = target.exceptions || []
      currentShift.value = target.shiftName || target.periodName || ''
      currentStatus.value = target.status || ''
      loadSignRecords()
    }
  } catch (error) {
    if (latestCalendar.isCurrent(requestId)) calendarError.value = true
  } finally {
    if (latestCalendar.isCurrent(requestId)) calendarLoading.value = false
  }
}

function selectDate(item) {
  if (!item || !item.currentMonth) return
  selectedDate.value = item.date
  currentRecord.value = item.record || null
  exceptions.value = item.exceptions || []
  currentShift.value = item.shiftName || item.periodName || ''
  currentStatus.value = item.status || ''
  loadSignRecords()
}

function dotClass(item) {
  const map = { normal: 'is-normal', late: 'is-late', early: 'is-early', absent: 'is-absent', weekend: 'is-rest', holiday: 'is-rest' }
  return map[item.status] || 'is-none'
}

function recordStatusText(rec) {
  const status = currentStatus.value
  if (status === 'absent') return '缺卡'
  if (rec.type === 'signIn' && status === 'late') return '迟到'
  if (rec.type === 'signOut' && status === 'early') return '早退'
  return '正常'
}


async function loadSignRecords() {
  const requestId = latestRecords.begin()
  recordsLoading.value = true
  recordsError.value = false
  recordsLoaded.value = false
  signRecords.value = []
  try {
    const res = await getTodaySignRecords({ employeeId: employeeId.value, date: selectedDate.value }, true)
    if (!latestRecords.isCurrent(requestId)) return
    if (!res || res.code !== 200 || !res.data || !Array.isArray(res.data.list)) throw new Error('打卡记录不可用')
    signRecords.value = res.data.list
    recordsLoaded.value = true
  } catch (error) {
    if (latestRecords.isCurrent(requestId)) recordsError.value = true
  } finally {
    if (latestRecords.isCurrent(requestId)) recordsLoading.value = false
  }
}

async function loadPatchCount() {
  const requestId = latestPatch.begin()
  patchCount.value = null
  patchLimit.value = null
  const month = currentYear.value + '-' + String(currentMonth.value).padStart(2, '0')
  try {
    const res = await getPatchCount({ employeeId: employeeId.value, month }, true)
    if (!latestPatch.isCurrent(requestId)) return
    if (res && res.code === 200 && res.data) {
      const count = res.data.count
      patchCount.value = count !== null && count !== undefined && count !== '' && Number.isFinite(Number(count)) ? Number(count) : null
      patchLimit.value = res.data.limit ?? null
    }
  } catch (error) {
    // A missing count remains unknown rather than being displayed as zero.
  }
}

// 详情行只显示到分钟，与设计稿一致
function formatShortTime(t) {
  if (!t) return '--:--'
  const s = String(t)
  const m = s.match(/(\d{1,2}):(\d{2})/)
  return m ? m[1].padStart(2, '0') + ':' + m[2] : s
}

function prevMonth() {
  if (currentMonth.value === 1) { currentYear.value--; currentMonth.value = 12 }
  else { currentMonth.value-- }
  loadCalendar()
  loadPatchCount()
}

function nextMonth() {
  if (currentMonth.value === 12) { currentYear.value++; currentMonth.value = 1 }
  else { currentMonth.value++ }
  loadCalendar()
  loadPatchCount()
}

async function loadStats() {
  const requestId = latestStats.begin()
  statsLoading.value = true
  statsError.value = false
  statsItems.value = []
  try {
    const res = await getAttendanceStats({ year: statsYear.value, month: statsMonth.value, employeeId: employeeId.value })
    if (!latestStats.isCurrent(requestId)) return
    const items = res && res.code === 200 ? attendanceStatsItems(res.data) : null
    if (!items) throw new Error('统计数据不可用')
    statsItems.value = items
  } catch (error) {
    if (latestStats.isCurrent(requestId)) statsError.value = true
  } finally {
    if (latestStats.isCurrent(requestId)) statsLoading.value = false
  }
}

function prevStatsMonth() {
  if (statsMonth.value === 1) { statsYear.value--; statsMonth.value = 12 }
  else { statsMonth.value-- }
  loadStats()
}

function nextStatsMonth() {
  if (statsMonth.value === 12) { statsYear.value++; statsMonth.value = 1 }
  else { statsMonth.value++ }
  loadStats()
}
</script>

<style lang="scss" scoped>
page { background-color: #F4F7FA; }
.myatt-page { min-height: 100vh; background: #F4F7FA; display: flex; flex-direction: column; }

/* ===== 页面标题 ===== */
.att-head { padding: 16rpx 40rpx 6rpx; }
.att-head-title { display: block; text-align: center; font-size: 48rpx; font-weight: 700; line-height: 1.35; letter-spacing: 1rpx; color: #1A1D28; }

/* ===== Tab ===== */
.att-tabs { display: flex; background: #fff; padding: 0 40rpx; border-bottom: 1rpx solid #F2F4F7; }
.att-tab { flex: 1; text-align: center; padding: 24rpx 0; position: relative; }
.att-tab-text { font-size: 28rpx; color: #7A869A; }
.att-tab.active .att-tab-text { color: #0B63CE; font-weight: 700; }
.att-tab.active::after { content: ''; position: absolute; bottom: 0; left: 50%; transform: translateX(-50%); width: 60rpx; height: 6rpx; background: #0B63CE; border-radius: 3rpx; }

/* ===== 月份 ===== */
.att-month-bar { display: flex; align-items: center; justify-content: space-between; padding: 22rpx 32rpx; background: #fff; }
.att-month-arrow { padding: 6rpx 8rpx; display: flex; align-items: center; }
.att-month-text { font-size: 32rpx; font-weight: 700; color: #1A1D28; letter-spacing: 1rpx; }

/* ===== 日历 ===== */
.att-calendar { background: #fff; padding: 0 24rpx 12rpx; }
.att-calendar-week { display: flex; padding-bottom: 10rpx; }
.att-week-item { flex: 1; text-align: center; font-size: 24rpx; color: #9AA3AF; padding: 6rpx 0; }
.att-calendar-grid { display: grid; grid-template-columns: repeat(7, 1fr); width: 100%; }
.att-day-cell { display: flex; flex-direction: column; align-items: center; justify-content: flex-start; padding: 8rpx 0; min-height: 92rpx; box-sizing: border-box; position: relative; }
.att-day-num { font-size: 28rpx; color: #1A1D28; width: 56rpx; height: 56rpx; line-height: 56rpx; text-align: center; border-radius: 50%; }
.day-other .att-day-num { color: #C9CFD9; }
.day-today .att-day-num { color: #0B63CE; font-weight: 700; }
.day-selected .att-day-num { background: #0B63CE; color: #fff; font-weight: 700; box-shadow: 0 4rpx 12rpx rgba(11, 99, 206, 0.24); }
.day-selected.day-today .att-day-num { background: #0B63CE; color: #fff; }
.att-day-dot { width: 8rpx; height: 8rpx; border-radius: 50%; margin-top: 6rpx; background: transparent; }
.att-day-dot.is-normal { background: #2F7DE5; }
.att-day-dot.is-late { background: #F08A24; }
.att-day-dot.is-early { background: #F5C443; }
.att-day-dot.is-absent { background: #E5484D; }
.att-day-dot.is-rest { background: #C9CFD9; }
.day-other .att-day-dot { opacity: 0.4; }

/* ===== 图例 ===== */
.att-legend { display: flex; align-items: center; background: #fff; padding: 4rpx 16rpx 20rpx; }
.att-legend-item { flex: 1; display: flex; align-items: center; justify-content: center; min-width: 0; }
.att-legend-dot { width: 12rpx; height: 12rpx; border-radius: 50%; margin-right: 8rpx; }
.att-legend-dot.is-normal { background: #2F7DE5; }
.att-legend-dot.is-late { background: #F08A24; }
.att-legend-dot.is-early { background: #F5C443; }
.att-legend-dot.is-absent { background: #E5484D; }
.att-legend-dot.is-rest { background: #C9CFD9; }
.att-legend-text { font-size: 22rpx; color: #7A869A; }

/* ===== 选中日详情 ===== */
.att-detail { margin: 20rpx 24rpx 0; background: #fff; border-radius: 20rpx; border: 1rpx solid #EFF2F7; padding: 26rpx 28rpx; }
.att-detail-head { display: flex; align-items: center; justify-content: space-between; }
.att-detail-title-wrap { display: flex; align-items: center; min-width: 0; }
.att-detail-title { font-size: 30rpx; font-weight: 700; color: #1A1D28; }
.att-detail-shift { margin-left: 12rpx; padding: 4rpx 14rpx; font-size: 22rpx; color: #0B63CE; background: rgba(11, 99, 206, 0.08); border-radius: 999rpx; }
.att-detail-status { font-size: 26rpx; font-weight: 600; color: #9AA3AF; }
.att-detail-status.st-normal { color: #0B63CE; }
.att-detail-status.st-late { color: #F08A24; }
.att-detail-status.st-early { color: #D9A400; }
.att-detail-status.st-absent { color: #E5484D; }
.att-detail-list { margin-top: 14rpx; }
.att-detail-row { display: flex; align-items: center; padding: 12rpx 0; }
.att-detail-icon { margin-right: 14rpx; }
.att-detail-label { font-size: 26rpx; color: #7A869A; width: 88rpx; }
.att-detail-time { font-size: 26rpx; font-weight: 600; color: #1A1D28; }
.att-detail-addr { margin-left: auto; font-size: 22rpx; color: #B0B7C3; max-width: 220rpx; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.att-detail-empty { padding: 30rpx 0; text-align: center; font-size: 26rpx; color: #B0B7C3; }
.att-detail-foot { display: flex; align-items: baseline; justify-content: flex-end; margin-top: 10rpx; padding-top: 16rpx; border-top: 1rpx solid #F2F4F7; }
.att-foot-label { font-size: 22rpx; color: #9AA3AF; margin-right: 8rpx; }
.att-foot-num { font-size: 30rpx; font-weight: 700; color: #0B63CE; }
.att-foot-limit { font-size: 22rpx; color: #9AA3AF; margin-left: 2rpx; }
.att-foot-unit { font-size: 22rpx; color: #9AA3AF; margin-left: 4rpx; }

/* ===== 异常事项 ===== */
.att-exception-section { margin: 0 24rpx 24rpx; background: #fff; border-radius: 24rpx; padding: 24rpx; box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.06); }
.att-section-title { font-size: 28rpx; font-weight: 700; color: #1A1D28; margin-bottom: 18rpx; }
.att-exception-item { display: flex; align-items: center; padding: 18rpx 0; border-bottom: 1rpx solid #F7F9FC; }
.att-exception-item:last-child { border-bottom: none; }
.att-exception-type { font-size: 24rpx; color: #0B63CE; background: rgba(11, 99, 206, 0.08); padding: 6rpx 18rpx; border-radius: 999rpx; margin-right: 16rpx; flex-shrink: 0; }
.att-exception-content { font-size: 25rpx; color: #4A5568; flex: 1; }

/* ===== 统计表 ===== */
.att-stats-tab { flex: 1; overflow-y: auto; padding-bottom: 48rpx; }
.att-stats-table { padding: 0 24rpx; }
.att-stats-group { background: #fff; border-radius: 24rpx; padding: 24rpx; margin-top: 20rpx; box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.06); }
.att-stats-group-title { font-size: 28rpx; font-weight: 700; color: #1A1D28; padding-bottom: 18rpx; border-bottom: 1rpx solid #F2F4F7; margin-bottom: 8rpx; }
.att-stats-row { display: flex; align-items: center; padding: 18rpx 0; border-bottom: 1rpx solid #F7F9FC; }
.att-stats-row:last-child { border-bottom: none; }
.att-stats-dot { width: 16rpx; height: 16rpx; border-radius: 50%; margin-right: 14rpx; flex-shrink: 0; }
.att-stats-dot.blue { background: #23BEF6; }
.att-stats-dot.red { background: #F73E10; }
.att-stats-dot.green { background: #2AC810; }
.att-stats-dot.orange { background: #FC7508; }
.att-stats-dot.yellow { background: #F6BB0B; }
.att-stats-dot.blue2 { background: #3776FA; }
.att-stats-label { flex: 1; font-size: 26rpx; color: #4A5568; }
.att-stats-value { font-size: 26rpx; color: #1A1D28; font-weight: 600; flex-shrink: 0; text-align: right; }

/* 实体白卡 + 极轻描边 */
.att-exception-section, .att-stats-group { border: 1rpx solid #EFF2F7; border-radius: 20rpx; box-shadow: none; }

.att-calendar-state { padding: 56rpx 16rpx; text-align: center; color: #596a7d; font-size: 26rpx; }
.att-calendar-retry { display: flex; align-items: center; justify-content: center; min-height: 88rpx; max-width: 220rpx; margin: 20rpx auto 0; color: #0b63ce; border: 1rpx solid #bcd5f3; border-radius: 12rpx; }
@media (min-width: 600px) {
  .att-head { padding: 8px 20px 3px; }
  .att-head-title { font-size: 24px; }
  .att-tabs { padding: 0 20px; }
  .att-tab { padding: 12px 0; }
  .att-tab-text { font-size: 14px; }
  .att-tab.active::after { width: 30px; height: 3px; }
  .att-month-bar { padding: 11px 16px; }
  .att-month-text { font-size: 16px; letter-spacing: .5px; }
  .att-calendar { padding: 0 12px 6px; }
  .att-calendar-week { padding-bottom: 5px; }
  .att-week-item { padding: 3px 0; font-size: 12px; }
  .att-day-cell { padding: 4px 0; min-height: 46px; }
  .att-day-num { font-size: 14px; width: 28px; height: 28px; line-height: 28px; }
  .att-day-dot { width: 4px; height: 4px; margin-top: 3px; }
  .att-legend { padding: 2px 8px 10px; }
  .att-legend-dot { width: 6px; height: 6px; margin-right: 4px; }
  .att-legend-text { font-size: 11px; }
  .att-detail { margin: 10px 12px 0; padding: 13px 14px; border-radius: 10px; }
  .att-detail-title { font-size: 15px; }
  .att-detail-shift { margin-left: 6px; padding: 2px 7px; font-size: 11px; }
  .att-detail-status { font-size: 13px; }
  .att-detail-list { margin-top: 7px; }
  .att-detail-row { padding: 6px 0; }
  .att-detail-icon { width: 17px !important; height: 17px !important; margin-right: 7px; }
  .att-detail-label { font-size: 13px; width: 44px; }
  .att-detail-time { font-size: 13px; }
  .att-detail-addr { font-size: 11px; max-width: 110px; }
  .att-detail-empty { padding: 15px 0; font-size: 13px; }
  .att-detail-foot { margin-top: 5px; padding-top: 8px; }
  .att-foot-label, .att-foot-limit, .att-foot-unit { font-size: 11px; }
  .att-foot-num { font-size: 15px; }
  .att-stats-label, .att-stats-value { font-size: 13px; }
  .att-exception-section { margin: 10px 12px 12px; padding: 12px; }
  .att-section-title, .att-stats-group-title { font-size: 14px; }
  .att-exception-item, .att-stats-row { padding: 9px 0; }
  .att-exception-type, .att-exception-content { font-size: 12px; }
  .att-stats-tab { padding-bottom: 24px; }
  .att-stats-table { padding: 0 12px; }
  .att-stats-group { padding: 12px; margin-top: 10px; }
  .att-calendar-state { padding: 28px 8px; font-size: 13px; }
  .att-calendar-retry { min-height: 44px; max-width: 110px; margin-top: 10px; border-radius: 6px; }
}
</style>
