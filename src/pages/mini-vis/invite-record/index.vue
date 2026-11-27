<template>
  <view class="ir-page">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <!-- 页头：左侧标题 + 右侧日历（按访问日期查询） -->
    <view class="ir-head-bar">
      <view class="ir-head">
        <text class="ir-head-title">{{ pageTitle }}</text>
        <picker class="ir-head-picker" mode="date" :value="dateFilter || today" @change="onDatePick">
          <view class="ir-head-cal" :class="{ 'ir-head-cal--on': !!dateFilter }" role="button" aria-label="按访问日期查询">
            <app-svg name="calendar" size="36rpx" :tone="dateFilter ? 'brand' : 'muted'" />
          </view>
        </picker>
      </view>
      <view v-if="dateFilter" class="ir-filter-tip">
        <text class="ir-filter-text">访问日期：{{ dateFilter }}</text>
        <text class="ir-filter-clear" role="button" @tap="clearDateFilter">清除</text>
      </view>
    </view>

    <view v-if="staff" class="ir-tabs">
      <view class="ir-tab" :class="{ active: tab === 'received' }" role="button" @tap="switchTab('received')">我的访客</view>
      <view class="ir-tab" :class="{ active: tab === 'submitted' }" role="button" @tap="switchTab('submitted')">我的预约</view>
    </view>

    <!-- 列表（文档 AppointmentItem：员工 submitted/received，或外部访客本人预约 /appointments） -->
    <view class="ir-list">
      <app-card
        class="ir-card"
        v-for="item in list"
        :key="item.appointmentId"
        padding="28rpx 24rpx"
        @click="goDetail(item)"
      >
        <view class="ir-card-head">
          <text class="ir-card-no">{{ item.appointmentNo }}</text>
          <app-status-tag domain="appointment" :value="item.appointmentStatus" />
        </view>
        <view class="ir-card-row">
          <text class="ir-row-label">被访人</text>
          <text class="ir-row-value">{{ item.host && item.host.hostName }}</text>
        </view>
        <view class="ir-card-row">
          <text class="ir-row-label">访客</text>
          <text class="ir-row-value">{{ visitorNames(item.visitors) }}</text>
        </view>
        <view class="ir-card-row">
          <text class="ir-row-label">访问时间</text>
          <text class="ir-row-value">{{ item.visitStartTime }} ~ {{ item.visitEndTime }}</text>
        </view>
        <view class="ir-card-row">
          <text class="ir-row-label">访问事由</text>
          <text class="ir-row-value">{{ item.visitPurpose }}</text>
        </view>
        <view class="ir-card-foot">
          <text class="ir-foot-status">审批：{{ approvalStatusLabel(item.approvalStatus) }}<text v-if="item.credentialStatus"> · 凭证：{{ item.credentialStatus }}</text></text>
        </view>
      </app-card>

      <view v-if="loading" class="ir-empty">正在加载预约…</view>
      <view v-else-if="loadError" class="ir-empty"><text>预约加载失败，请检查网络后重试</text><view role="button" class="ir-retry" @tap="loadList(page === 0)">重新加载</view></view>
      <view v-else-if="list.length === 0" class="ir-empty">
        <text>{{ needBind ? '当前微信账号未绑定访客档案' : emptyText }}</text>
      </view>
    </view>

    <!-- 未绑定访客档案：引导绑定已有档案（外部访客） -->
    <view v-if="showBind" class="ir-mask" @tap="closeBind">
      <view class="ir-bind" @tap.stop>
        <view class="ir-bind-title">请绑定预约证件</view>
        <view class="ir-bind-desc">当前微信账号未绑定访客档案，请选择证件类型并输入证件号进行绑定</view>

        <view class="ir-bind-field">
          <text class="ir-bind-label">证件类型</text>
          <picker mode="selector" :range="idTypeLabels" :value="bindIdTypeIndex" @change="onBindIdTypeChange">
            <view class="ir-bind-picker">
              <text class="ir-bind-value">{{ idTypeLabels[bindIdTypeIndex] }}</text>
              <app-svg name="chevron-right" size="28rpx" tone="muted" />
            </view>
          </picker>
        </view>

        <view class="ir-bind-field">
          <text class="ir-bind-label">证件号码</text>
          <input class="ir-bind-input" type="text" placeholder="请输入证件号码" placeholder-class="ir-bind-ph" v-model="bindIdNo" />
        </view>

        <view class="ir-bind-btns">
          <view class="ir-bind-btn ir-bind-btn--cancel" @tap="closeBind">暂不</view>
          <view class="ir-bind-btn ir-bind-btn--ok" @tap="confirmBind">绑定</view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { createLatestRequest } from '@/utils/latest-request'
import { onLoad, onReachBottom } from '@dcloudio/uni-app'
import {
  getSubmittedAppointments,
  getReceivedAppointments,
  getMyAppointments,
  bindVisitor,
  wxLoginCode,
  isStaff
} from '@/api/visitor'
import {
  approvalStatusLabel,
  ID_TYPES
} from '@/utils/visitor'
import { hideLoading, showLoading } from '@/composables/use-loading'

const staff = ref(false)
const tab = ref('received')
const dateFilter = ref('')
const today = todayStr()
const list = ref([])
const loading = ref(false)
const loadError = ref(false)
const latestRequest = createLatestRequest()
const page = ref(0)
const pageSize = 10
const lastPage = ref(false)
const needBind = ref(false)
const showBind = ref(false)
const bindIdTypeIndex = ref(0)
const bindIdNo = ref('')

const idTypeLabels = computed(() => ID_TYPES.map((i) => i.label))

const pageTitle = computed(() => (staff.value && tab.value === 'received' ? '我的访客' : '我的预约'))

const emptyText = computed(() => {
  if (dateFilter.value) return '当日暂无预约记录'
  if (!staff.value) return '暂无预约记录'
  return tab.value === 'submitted' ? '暂无我的预约' : '暂无我的访客'
})

function todayStr() {
  const d = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate())
}

function onDatePick(e) {
  const next = (e && e.detail && e.detail.value) || ''
  if (next === dateFilter.value) return
  dateFilter.value = next
  loadList(true)
}

function clearDateFilter() {
  if (!dateFilter.value) return
  dateFilter.value = ''
  loadList(true)
}

onLoad(() => {
  staff.value = isStaff()
  loadList(true)
})

onReachBottom(() => {
  if (!lastPage.value && !loading.value && !loadError.value) loadList(false)
})

async function loadList(reset) {
  if (!reset && loading.value) return
  const requestId = latestRequest.begin()
  const nextPage = reset ? 1 : page.value + 1
  const selectedTab = tab.value
  if (reset) { page.value = 0; list.value = []; lastPage.value = false; needBind.value = false }
  loading.value = true
  loadError.value = false
  try {
    const params = { pageNum: nextPage, pageSize }
    // 接口按「访问开始时间下限 + 访问结束时间上限」过滤，单日查询覆盖当天全天
    if (dateFilter.value) {
      params.beginTime = dateFilter.value + ' 00:00:00'
      params.endTime = dateFilter.value + ' 23:59:59'
    }
    let res
    if (staff.value) {
      const api = selectedTab === 'submitted' ? getSubmittedAppointments : getReceivedAppointments
      res = await api(params)
    } else {
      const wxCode = await wxLoginCode()
      try {
        res = await getMyAppointments(params, { wxCode })
      } catch (e) {
        if (e && e.code === 401 && !String(e.msg || '').includes('未绑定')) {
          const freshCode = await wxLoginCode()
          res = await getMyAppointments(params, { wxCode: freshCode })
        } else throw e
      }
    }
    if (!latestRequest.isCurrent(requestId)) return
    if (!res || res.code !== 200 || !res.data || !Array.isArray(res.data.list)) throw new Error('Invalid list response')
    const arr = res.data.list
    needBind.value = false
    list.value = reset ? arr : list.value.concat(arr)
    page.value = nextPage
    lastPage.value = arr.length < pageSize
  } catch (e) {
    if (!latestRequest.isCurrent(requestId)) return
    if (!staff.value && e && e.code === 401 && String(e.msg || '').includes('未绑定')) {
      needBind.value = true
      list.value = []
      openBind()
    } else loadError.value = true
  } finally {
    if (latestRequest.isCurrent(requestId)) loading.value = false
  }
}

function switchTab(next) {
  if (tab.value === next) return
  tab.value = next
  loadList(true)
}

function openBind() {
  bindIdNo.value = ''
  showBind.value = true
}

function closeBind() { showBind.value = false }

function onBindIdTypeChange(e) {
  bindIdTypeIndex.value = Number(e.detail.value)
}

async function confirmBind() {
  const idNo = String(bindIdNo.value || '').trim()
  if (!idNo) { uni.showToast({ title: '请输入证件号码', icon: 'none' }); return }
  const idType = ID_TYPES[bindIdTypeIndex.value].value
  showLoading({ title: '绑定中...', mask: true })
  try {
    const wxCode = await wxLoginCode()
    const res = await bindVisitor({ idType, idNo }, { wxCode, silent: true })
    const data = (res && res.data) || {}
    hideLoading()
    uni.showToast({
      title: data.visitorName ? '绑定成功：' + data.visitorName : ((res && res.msg) || '绑定成功'),
      icon: 'none'
    })
    showBind.value = false
    needBind.value = false
    loadList(true)
  } catch (e) {
    hideLoading()
    uni.showToast({ title: (e && e.msg) || '绑定失败', icon: 'none' })
  }
}

function visitorNames(visitors) {
  if (!visitors || !visitors.length) return ''
  return visitors.map((v) => v.visitorName).join('、')
}

function goDetail(item) {
  uni.navigateTo({ url: '/pages/mini-vis/approval-detail/index?id=' + item.appointmentId })
}
</script>


<style scoped>
.ir-tabs { display: flex; max-width: 720px; margin: 0 auto; background: #fff; }
.ir-tab { flex: 1; text-align: center; padding: 24rpx; font-size: 28rpx; color: #657287; border-bottom: 4rpx solid transparent; }
.ir-tab.active { color: #0b63ce; font-weight: 700; border-bottom-color: #0b63ce; }
.ir-retry { padding: 24rpx; color: #0b63ce; }
.ir-list { max-width: 720px; margin: 0 auto; box-sizing: border-box; }
.ir-row-value { min-width: 0; overflow-wrap: anywhere; }
.ir-page { min-height: 100vh; background: #F4F7FA; }

/* ===== 页头：左标题 + 右侧日期查询 ===== */
.ir-head-bar { background: #fff; }
.ir-head { display: flex; align-items: center; justify-content: space-between; width: 100%; max-width: 720px; margin: 0 auto; padding: 16rpx 32rpx 8rpx; box-sizing: border-box; }
.ir-head-title { font-size: 48rpx; font-weight: 700; line-height: 1.35; letter-spacing: 1rpx; color: #1A1D28; text-align: left; }
.ir-head-picker { flex-shrink: 0; }
.ir-head-cal { display: flex; align-items: center; justify-content: center; width: 64rpx; height: 64rpx; border-radius: 18rpx; border: 1rpx solid #E3E8F0; background: #FFFFFF; transition: transform 160ms ease-out; }
.ir-head-cal:active { transform: scale(0.94); }
.ir-head-cal--on { border-color: #0B63CE; background: #E6F0FD; }
.ir-filter-tip { display: flex; align-items: center; justify-content: space-between; width: 100%; max-width: 720px; margin: 0 auto; padding: 4rpx 32rpx 12rpx; box-sizing: border-box; }
.ir-filter-text { font-size: 24rpx; color: #7A869A; }
.ir-filter-clear { font-size: 24rpx; font-weight: 600; color: #0B63CE; padding: 4rpx 0 4rpx 16rpx; }



.ir-list { padding: 24rpx 24rpx 48rpx; }
/* 卡片外观由 app-card 提供，这里只控列表间距 */
.ir-card { margin-bottom: 24rpx; }
.ir-card-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20rpx; }
.ir-card-no { font-size: 26rpx; color: #9AA3AF; }
.ir-card-row { display: flex; margin-bottom: 14rpx; }
.ir-row-label { width: 150rpx; font-size: 25rpx; color: #9AA3AF; flex-shrink: 0; }
.ir-row-value { font-size: 25rpx; color: #1A1D28; flex: 1; }
.ir-card-foot { display: flex; align-items: center; justify-content: flex-end; margin-top: 18rpx; padding-top: 18rpx; border-top: 1rpx solid #F2F4F7; }
.ir-foot-status { font-size: 24rpx; color: #7A869A; }
.ir-empty { text-align: center; color: #B0B7C3; padding-top: 200rpx; font-size: 28rpx; }

.ir-mask { position: fixed; inset: 0; background: rgba(17, 38, 64, 0.45); z-index: 100; display: flex; align-items: center; justify-content: center; }
.ir-bind { width: 82%; background: #fff; border-radius: 28rpx; padding: 44rpx 36rpx 36rpx; box-shadow: 0 12rpx 40rpx rgba(17, 45, 78, 0.12); }
.ir-bind-title { font-size: 34rpx; font-weight: 700; color: #1A1D28; text-align: center; margin-bottom: 16rpx; }
.ir-bind-desc { font-size: 26rpx; color: #7A869A; line-height: 1.6; margin-bottom: 32rpx; }
.ir-bind-field { margin-bottom: 24rpx; }
.ir-bind-label { display: block; font-size: 26rpx; color: #1A1D28; font-weight: 600; margin-bottom: 12rpx; }
.ir-bind-picker { display: flex; align-items: center; justify-content: space-between; height: 92rpx; padding: 0 24rpx; background: #F4F7FA; border-radius: 16rpx; }
.ir-bind-value { font-size: 30rpx; color: #1A1D28; }
.ir-bind-input { height: 92rpx; padding: 0 24rpx; background: #F4F7FA; border-radius: 16rpx; font-size: 30rpx; color: #1A1D28; }
.ir-bind-ph { color: #B0B8C4; font-size: 28rpx; }
.ir-bind-btns { display: flex; gap: 24rpx; margin-top: 32rpx; }
.ir-bind-btn { flex: 1; height: 88rpx; border-radius: 44rpx; display: flex; align-items: center; justify-content: center; font-size: 30rpx; }
.ir-bind-btn--cancel { background: #F0F2F5; color: #7A869A; }
.ir-bind-btn--ok { background: linear-gradient(135deg, #0B63CE 0%, #4DA8E5 100%); color: #fff; font-weight: 600; box-shadow: 0 8rpx 24rpx rgba(11, 99, 206, 0.24); }

/* Light surface and readable secondary information. */
.ir-card { border: 1rpx solid #e5ebf2; border-radius: 16rpx; box-shadow: none; } .ir-row-label, .ir-card-no { color: #596a7d; } .ir-empty { color: #657287; }
@media (min-width: 600px) and (max-width: 1023px) {
  .ir-list { padding: 12px 12px 24px; }
  .ir-empty { padding-top: 100px; font-size: 14px; }
  .ir-retry { padding: 12px; min-height: 44px; box-sizing: border-box; }
  .ir-bind { border-radius: 14px; padding: 22px 18px 18px; }
  .ir-bind-title { font-size: 17px; margin-bottom: 8px; }
  .ir-bind-desc { font-size: 13px; margin-bottom: 16px; }
  .ir-bind-field { margin-bottom: 12px; }
  .ir-bind-label { font-size: 13px; margin-bottom: 6px; }
  .ir-bind-picker, .ir-bind-input { height: 46px; padding: 0 12px; border-radius: 8px; }
  .ir-bind-value, .ir-bind-input { font-size: 15px; }
  .ir-bind-ph { font-size: 14px; }
  .ir-bind-picker :deep(.app-svg) { width: 14px !important; height: 14px !important; }
  .ir-bind-btns { gap: 12px; margin-top: 16px; }
  .ir-bind-btn { height: 44px; border-radius: 22px; font-size: 15px; }
}
@media (min-width: 600px) {
  .ir-head { padding: 8px 16px 4px; }
  .ir-head-title { font-size: 24px; }
  .ir-head-cal { width: 32px; height: 32px; border-radius: 9px; }
  .ir-head-cal :deep(.app-svg) { width: 18px !important; height: 18px !important; }
  .ir-filter-tip { padding: 2px 16px 6px; }
  .ir-filter-text, .ir-filter-clear { font-size: 12px; }
}
@media (max-height: 400px) { .ir-bind { max-height: calc(100vh - 80px); overflow-y: auto; } }
</style>
