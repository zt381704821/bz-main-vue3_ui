<template>
  <view class="visit-form">
    <app-nav-bar theme="white" title="IOE · 企业智慧空间" />

    <view class="visit-body">
      <view class="visit-head">
        <text class="visit-title">访客预约</text>
        <text class="visit-intro">填写来访信息，提交预约申请</text>
      </view>

      <!-- 预约信息 -->
      <view class="visit-card">
        <view class="visit-row" hover-class="visit-row--hover" :hover-stay-time="80" @tap="goSelectHost">
          <view class="visit-row-label">
            <text>被访人</text>
            <text class="visit-required">*</text>
          </view>
          <view class="visit-row-value">
            <text :class="host.hostName ? 'visit-value' : 'visit-value-empty'">{{ host.hostName || '请选择被访人' }}</text>
            <app-svg name="chevron-right" size="28rpx" tone="muted" />
          </view>
        </view>

        <view class="visit-row visit-row--stack" v-if="host.regions && host.regions.length">
          <view class="visit-row-label">
            <text>访问区域</text>
            <text class="visit-required">*</text>
          </view>
          <view class="region-chips">
            <view
              v-for="rg in host.regions"
              :key="rg.regionId"
              :class="regionIds.indexOf(rg.regionId) >= 0 ? 'region-chip region-chip--on' : 'region-chip'"
              @tap="toggleRegion(rg.regionId)"
            >
              {{ rg.regionName }}
            </view>
          </view>
        </view>

        <view class="visit-row" hover-class="visit-row--hover" :hover-stay-time="80" @tap="onShowStartPicker">
          <view class="visit-row-label">
            <text>开始时间</text>
            <text class="visit-required">*</text>
          </view>
          <view class="visit-row-value">
            <app-svg name="calendar-date" size="30rpx" tone="muted" />
            <text :class="startTime ? 'visit-value' : 'visit-value-empty'">{{ startTime || '请选择开始时间' }}</text>
            <app-svg name="chevron-right" size="28rpx" tone="muted" />
          </view>
        </view>

        <view class="visit-row" hover-class="visit-row--hover" :hover-stay-time="80" @tap="onShowEndPicker">
          <view class="visit-row-label">
            <text>结束时间</text>
            <text class="visit-required">*</text>
          </view>
          <view class="visit-row-value">
            <app-svg name="calendar-date" size="30rpx" tone="muted" />
            <text :class="endTime ? 'visit-value' : 'visit-value-empty'">{{ endTime || '请选择结束时间' }}</text>
            <app-svg name="chevron-right" size="28rpx" tone="muted" />
          </view>
        </view>

        <view class="visit-row visit-row--stack">
          <view class="visit-row-label">
            <text>访问事由</text>
            <text class="visit-required">*</text>
          </view>
          <textarea
            class="visit-textarea"
            maxlength="200"
            placeholder="请输入访问事由"
            placeholder-class="visit-placeholder"
            v-model="visitPurpose"
          />
        </view>
      </view>

      <!-- 主访客 -->
      <view class="visit-section-title">主访客信息</view>

      <view class="visit-card">
        <view class="visit-row">
          <view class="visit-row-label">
            <text>访客姓名</text>
            <text class="visit-required">*</text>
          </view>
          <input
            class="visit-input"
            type="text"
            placeholder="请输入访客姓名"
            placeholder-class="visit-placeholder"
            v-model="visitor.visitorName"
          />
        </view>

        <view class="visit-row">
          <view class="visit-row-label"><text>访客类型</text></view>
          <picker
            class="visit-row-picker"
            mode="selector"
            :range="visitorTypeLabels"
            :value="visitorTypeIndex"
            @change="onVisitorTypeChange"
          >
            <view class="visit-row-value">
              <text class="visit-value">{{ visitorTypeLabel(visitor.visitorType) }}</text>
              <app-svg name="chevron-right" size="28rpx" tone="muted" />
            </view>
          </picker>
        </view>

        <view class="visit-row">
          <view class="visit-row-label"><text>访客手机号</text></view>
          <input
            class="visit-input"
            type="number"
            maxlength="11"
            placeholder="选填"
            placeholder-class="visit-placeholder"
            v-model="visitor.phone"
          />
        </view>

        <view class="visit-row">
          <view class="visit-row-label"><text>企业名称</text></view>
          <input
            class="visit-input"
            type="text"
            placeholder="选填"
            placeholder-class="visit-placeholder"
            v-model="visitor.companyName"
          />
        </view>

        <view class="visit-row">
          <view class="visit-row-label"><text>车牌号</text></view>
          <input
            class="visit-input"
            type="text"
            maxlength="8"
            placeholder="选填"
            placeholder-class="visit-placeholder"
            v-model="visitor.carNo"
          />
        </view>

        <view class="visit-row">
          <view class="visit-row-label">
            <text>证件类型</text>
            <text class="visit-required">*</text>
          </view>
          <picker
            class="visit-row-picker"
            mode="selector"
            :range="idTypeLabels"
            :value="idTypeIndex"
            @change="onIdTypeChange"
          >
            <view class="visit-row-value">
              <text class="visit-value">{{ idTypeLabel(visitor.idType) }}</text>
              <app-svg name="chevron-right" size="28rpx" tone="muted" />
            </view>
          </picker>
        </view>

        <view class="visit-row">
          <view class="visit-row-label">
            <text>证件号码</text>
            <text class="visit-required">*</text>
          </view>
          <input
            class="visit-input"
            type="text"
            placeholder="请输入证件号码"
            placeholder-class="visit-placeholder"
            v-model="visitor.idNo"
          />
        </view>

        <!-- 照片为选填，接口仅接受已上传地址 -->
        <view class="visit-row visit-row--stack">
          <view class="visit-row-label"><text>访客照片（选填）</text></view>
          <app-visitor-photo v-model="visitor.photoUrl" />
          <text class="visit-note">照片上传暂不可用，提交前请移除本地照片</text>
        </view>
      </view>

      <!-- 同行人 -->
      <view class="visit-section-title">
        <text>同行人员（选填）</text>
        <text class="visit-section-action" @tap.stop="goCompanions">管理</text>
      </view>

      <view class="visit-card" v-if="companions.length">
        <view class="companion-item" v-for="(c, ci) in companions" :key="ci">
          <text class="companion-name">{{ c.visitorName }}</text>
          <text class="companion-meta">{{ idTypeLabel(c.idType) }} · {{ c.idNo }}</text>
        </view>
      </view>
      <view class="companion-empty" v-else @tap="goCompanions">
        <app-svg name="plus" size="28rpx" />
        <text class="companion-empty-text">添加同行人</text>
      </view>

      <!-- 提交 -->
      <view
        class="visit-submit"
        role="button"
        :aria-disabled="submitting"
        hover-class="visit-submit--active"
        :hover-stay-time="80"
        @tap="onSubmit"
      >
        <text class="visit-submit-text">{{ submitting ? '提交中…' : '提交预约' }}</text>
      </view>
    </view>

    <!-- 时间选择器 -->
    <view v-if="showTimePicker" class="time-mask" @tap="onCancelPicker">
      <view class="time-sheet" @tap.stop>
        <view class="time-sheet-head">
          <text class="time-cancel" @tap="onCancelPicker">取消</text>
          <text class="time-title">{{ pickerMode === 'start' ? '开始时间' : '结束时间' }}</text>
          <text class="time-confirm" @tap="onConfirmPicker">确定</text>
        </view>
        <picker-view class="time-picker-view" :value="pickerValue" @change="onPickerChange" @columnchange="onPickerColumnChange">
          <picker-view-column><view class="time-col" v-for="(y, i) in years" :key="'y'+i">{{ y }}年</view></picker-view-column>
          <picker-view-column><view class="time-col" v-for="(m, i) in months" :key="'m'+i">{{ m }}月</view></picker-view-column>
          <picker-view-column><view class="time-col" v-for="(d, i) in days" :key="'d'+i">{{ d }}日</view></picker-view-column>
          <picker-view-column><view class="time-col" v-for="(h, i) in hours" :key="'h'+i">{{ h }}时</view></picker-view-column>
          <picker-view-column><view class="time-col" v-for="(mi, i) in minutes" :key="'mi'+i">{{ mi }}分</view></picker-view-column>
        </picker-view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { hasUnuploadedVisitorPhoto } from '@/utils/visitor-photo-contract'
import { ref } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { VISITOR_TYPES, ID_TYPES, visitorTypeLabel, idTypeLabel } from '@/utils/visitor'
import { submitAppointment, wxLoginCode, isStaff } from '@/api/visitor'
import { hideLoading, showLoading } from '@/composables/use-loading'

const COMPANION_KEY = 'visitor_companions'
const HOST_KEY = 'visitor_selected_host'

const fromVisitor = ref(false)
const submitting = ref(false)
const host = ref({})
const regionIds = ref([])
const visitPurpose = ref('')
const visitor = ref({
  visitorName: '',
  visitorType: '1',
  phone: '',
  companyName: '',
  carNo: '',
  idType: 'ID_CARD_2',
  idNo: '',
  photoUrl: ''
})
const visitorTypeLabels = VISITOR_TYPES.map((i) => i.label)
const idTypeLabels = ID_TYPES.map((i) => i.label)
const visitorTypeIndex = ref(0)
const idTypeIndex = ref(0)
const companions = ref([])
const startTime = ref('')
const endTime = ref('')
const showTimePicker = ref(false)
const pickerMode = ref('start')
const pickerValue = ref([0, 0, 0, 0, 0])
const years = ref([])
const months = ref([])
const days = ref([])
const hours = ref([])
const minutes = ref([])
const startRange = ref({ y: 0, m: 0, d: 0, h: 0, mi: 0 })
const endRange = ref({ y: 0, m: 0, d: 0, h: 0, mi: 0 })

onLoad((options) => {
  fromVisitor.value = !!(options && options.from === 'visitor')
  initPickerData()
})

onShow(() => {
  const selected = uni.getStorageSync(HOST_KEY)
  if (selected && selected.hostId) {
    host.value = selected
    regionIds.value = []
    uni.removeStorageSync(HOST_KEY)
  }
  companions.value = uni.getStorageSync(COMPANION_KEY) || []
})

function goMyAppointments() {
  uni.navigateTo({ url: '/pages/mini-vis/invite-record/index' })
}

function goSelectHost() {
  uni.navigateTo({ url: '/pages/mini-vis/host-list/index' })
}

function toggleRegion(id) {
  const idx = regionIds.value.indexOf(id)
  if (idx >= 0) regionIds.value.splice(idx, 1)
  else regionIds.value.push(id)
}

function goCompanions() {
  uni.navigateTo({ url: '/pages/mini-vis/together/index' })
}

function onVisitorTypeChange(e) {
  visitorTypeIndex.value = Number(e.detail.value)
  visitor.value.visitorType = VISITOR_TYPES[visitorTypeIndex.value].value
}

function onIdTypeChange(e) {
  idTypeIndex.value = Number(e.detail.value)
  visitor.value.idType = ID_TYPES[idTypeIndex.value].value
}

function isValidPhone(phone) {
  return !phone || /^1[3-9]\d{9}$/.test(phone)
}

function initPickerData() {
  const now = new Date()
  years.value = []
  months.value = []
  days.value = []
  hours.value = []
  minutes.value = []
  for (let i = now.getFullYear(); i <= now.getFullYear() + 2; i++) years.value.push(i)
  for (let i = 1; i <= 12; i++) months.value.push(pad(i))
  for (let i = 1; i <= 31; i++) days.value.push(pad(i))
  for (let i = 0; i <= 23; i++) hours.value.push(pad(i))
  for (let i = 0; i <= 59; i++) minutes.value.push(pad(i))
  const start = parseIntoRange(now)
  startRange.value = start
  endRange.value = { ...start }
  pickerValue.value = [0, start.m - 1, start.d - 1, start.h, start.mi]
}

function pad(n) { return n < 10 ? '0' + n : '' + n }

function parseIntoRange(d) {
  return { y: d.getFullYear(), m: d.getMonth() + 1, d: d.getDate(), h: d.getHours(), mi: d.getMinutes() }
}

function getDaysInMonth(y, m) { return new Date(y, m, 0).getDate() }

function onShowStartPicker() { openPicker('start') }
function onShowEndPicker() { openPicker('end') }

function openPicker(mode) {
  pickerMode.value = mode
  const r = mode === 'start' ? startRange.value : endRange.value
  const yi = Math.max(0, years.value.indexOf(r.y))
  const mi = Math.max(0, months.value.indexOf(pad(r.m)))
  const di = Math.max(0, days.value.indexOf(pad(r.d)))
  const hi = Math.max(0, hours.value.indexOf(pad(r.h)))
  const ni = Math.max(0, minutes.value.indexOf(pad(r.mi)))
  pickerValue.value = [yi, mi, di, hi, ni]
  showTimePicker.value = true
}

function onPickerChange(e) {
  const v = e.detail.value
  pickerValue.value = v
  const y = years.value[v[0]]
  const m = parseInt(months.value[v[1]], 10)
  const maxDay = getDaysInMonth(y, m)
  let d = parseInt(days.value[v[2]], 10)
  if (d > maxDay) {
    d = maxDay
    pickerValue.value[2] = days.value.indexOf(pad(d))
  }
  if (pickerMode.value === 'start') {
    startRange.value = { y, m, d, h: parseInt(hours.value[v[3]], 10), mi: parseInt(minutes.value[v[4]], 10) }
  } else {
    endRange.value = { y, m, d, h: parseInt(hours.value[v[3]], 10), mi: parseInt(minutes.value[v[4]], 10) }
  }
}

function onPickerColumnChange(e) {
  const col = e.detail.column
  const val = e.detail.value
  if (col === 1) {
    const y = years.value[pickerValue.value[0]]
    const m = parseInt(months.value[val], 10)
    const maxDay = getDaysInMonth(y, m)
    const curDay = parseInt(days.value[pickerValue.value[2]], 10)
    if (curDay > maxDay) {
      const nv = pickerValue.value.slice()
      nv[2] = days.value.indexOf(pad(maxDay))
      pickerValue.value = nv
    }
  }
}

function onConfirmPicker() {
  const r = pickerMode.value === 'start' ? startRange.value : endRange.value
  const val = `${r.y}-${pad(r.m)}-${pad(r.d)} ${pad(r.h)}:${pad(r.mi)}:00`
  if (pickerMode.value === 'start') startTime.value = val
  else endTime.value = val
  showTimePicker.value = false
}

function onCancelPicker() { showTimePicker.value = false }

async function onSubmit() {
  if (submitting.value) return
  if (!host.value.hostId) { uni.showToast({ title: '请选择被访人', icon: 'none' }); return }
  if (!regionIds.value.length) { uni.showToast({ title: '请至少选择一个访问区域', icon: 'none' }); return }
  if (!startTime.value) { uni.showToast({ title: '请选择访问开始时间', icon: 'none' }); return }
  if (!endTime.value) { uni.showToast({ title: '请选择访问结束时间', icon: 'none' }); return }
  if (new Date(endTime.value.replace(/-/g, '/')) <= new Date(startTime.value.replace(/-/g, '/'))) {
    uni.showToast({ title: '结束时间必须晚于开始时间', icon: 'none' }); return
  }
  if (!visitPurpose.value.trim()) { uni.showToast({ title: '请输入访问事由', icon: 'none' }); return }
  if (!visitor.value.visitorName.trim()) { uni.showToast({ title: '请输入主访客姓名', icon: 'none' }); return }
  if (!visitor.value.idNo.trim()) { uni.showToast({ title: '请选择证件类型并填写证件号码', icon: 'none' }); return }
  if (!isValidPhone(visitor.value.phone)) { uni.showToast({ title: '访客手机号格式不正确', icon: 'none' }); return }

  const companionList = (uni.getStorageSync(COMPANION_KEY) || []).map((c) => ({
    visitorName: c.visitorName,
    visitorType: c.visitorType,
    phone: c.phone || '',
    companyName: c.companyName || '',
    carNo: c.carNo || '',
    idType: c.idType,
    idNo: c.idNo,
    photoUrl: c.photoUrl || ''
  }))

  if (hasUnuploadedVisitorPhoto(visitor.value, companionList)) {
    uni.showToast({ title: '照片上传暂不可用，请移除照片后提交', icon: 'none', duration: 3000 })
    return
  }

  const payload = {
    hostId: host.value.hostId,
    visitStartTime: startTime.value,
    visitEndTime: endTime.value,
    visitPurpose: visitPurpose.value.trim(),
    regionIds: regionIds.value,
    visitor: {
      visitorName: visitor.value.visitorName.trim(),
      visitorType: visitor.value.visitorType || '1',
      phone: visitor.value.phone,
      companyName: visitor.value.companyName.trim(),
      carNo: visitor.value.carNo.trim(),
      idType: visitor.value.idType,
      idNo: visitor.value.idNo.trim(),
      photoUrl: visitor.value.photoUrl || ''
    },
    companions: companionList
  }

  submitting.value = true
  showLoading({ title: '提交中...', mask: true })
  try {
    const opts = {}
    if (!isStaff()) opts.wxCode = await wxLoginCode()
    const res = await submitAppointment(payload, opts)
    hideLoading()
    uni.showToast({ title: (res && res.msg) || '预约提交成功', icon: 'none' })
    uni.removeStorageSync(COMPANION_KEY)
    setTimeout(() => {
      uni.redirectTo({ url: '/pages/mini-vis/invite-record/index' })
    }, 800)
  } catch (e) {
    hideLoading()
    submitting.value = false
  }
}
</script>

<style lang="scss" scoped>
.visit-form {
  min-height: 100vh;
  background: #F4F7FA;
  color: #1A1D28;
}

/* 设计稿中导航与页面同为白底 */
.visit-form :deep(.app-nav--white) {
  border-bottom: 0;
}

/* ========== 主体 ========== */
.visit-body {
  box-sizing: border-box;
  width: 100%;
  max-width: 768px;
  margin: 0 auto;
  padding: 20rpx 24rpx calc(60rpx + env(safe-area-inset-bottom));
}

.visit-head {
  padding: 8rpx 8rpx 28rpx;
}

.visit-title {
  display: block;
  text-align: left;
  font-size: 48rpx;
  font-weight: 700;
  line-height: 1.35;
  letter-spacing: 1rpx;
  color: #1A1D28;
}

.visit-intro {
  display: block;
  margin-top: 12rpx;
  text-align: left;
  color: #6B7A90;
  font-size: 26rpx;
  line-height: 1.5;
}

/* ========== 表单卡片 ========== */
.visit-card {
  margin-bottom: 24rpx;
  border-radius: 24rpx;
  background: #FFFFFF;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.05);
}

.visit-row {
  display: flex;
  align-items: center;
  box-sizing: border-box;
  min-height: 104rpx;
  padding: 0 28rpx;
}

.visit-row + .visit-row {
  border-top: 1rpx solid #F1F4F8;
}

.visit-row--hover {
  background: #F7FAFF;
}

.visit-row--stack {
  flex-direction: column;
  align-items: stretch;
  padding: 26rpx 28rpx;
  gap: 16rpx;
}

.visit-row-label {
  display: flex;
  align-items: center;
  flex-shrink: 0;
  font-size: 30rpx;
  font-weight: 500;
  color: #1A1D28;
}

.visit-required {
  margin-left: 4rpx;
  color: #E64340;
  font-size: 28rpx;
}

.visit-row-value {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex: 1;
  min-width: 0;
  margin-left: 20rpx;
  gap: 8rpx;
}

/* picker 只包裹右侧取值，占满剩余宽度并靠右 */
.visit-row-picker {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex: 1;
  min-width: 0;
  margin-left: 20rpx;
}

.visit-row-picker .visit-row-value {
  margin-left: 0;
}

.visit-value {
  font-size: 30rpx;
  color: #1A1D28;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.visit-value-empty {
  font-size: 28rpx;
  color: #9AA7B8;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.visit-input {
  flex: 1;
  min-width: 0;
  margin-left: 20rpx;
  height: 60rpx;
  font-size: 30rpx;
  color: #1A1D28;
  text-align: right;
}

.visit-placeholder {
  color: #9AA7B8;
  font-size: 28rpx;
}

.visit-textarea {
  box-sizing: border-box;
  width: 100%;
  min-height: 150rpx;
  padding: 20rpx 24rpx;
  border-radius: 16rpx;
  background: #F7F9FC;
  font-size: 28rpx;
  line-height: 1.5;
  color: #1A1D28;
}

.visit-note {
  color: #9AA7B8;
  font-size: 24rpx;
  line-height: 1.5;
}

/* 访问区域选择 */
.region-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.region-chip {
  padding: 12rpx 28rpx;
  border: 2rpx solid transparent;
  border-radius: 32rpx;
  background: #F7F9FC;
  color: #4A5568;
  font-size: 26rpx;
}

.region-chip--on {
  border-color: #0B63CE;
  background: #E6F0FD;
  color: #0B63CE;
  font-weight: 700;
}

/* ========== 分组标题 ========== */
.visit-section-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20rpx 8rpx 16rpx;
  color: #6B7A90;
  font-size: 26rpx;
  font-weight: 600;
}

.visit-section-action {
  color: #0B63CE;
  font-size: 26rpx;
  font-weight: 500;
}

/* ========== 同行人 ========== */
.companion-item {
  display: flex;
  align-items: baseline;
  padding: 24rpx 28rpx;
}

.companion-item + .companion-item {
  border-top: 1rpx solid #F1F4F8;
}

.companion-name {
  margin-right: 16rpx;
  color: #1A1D28;
  font-size: 28rpx;
  font-weight: 600;
}

.companion-meta {
  color: #9AA7B8;
  font-size: 24rpx;
}

.companion-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  padding: 28rpx;
  border: 2rpx dashed #B9D4F7;
  border-radius: 24rpx;
  background: #F3F8FF;
}

.companion-empty-text {
  color: #0B63CE;
  font-size: 28rpx;
}

/* ========== 提交按钮 ========== */
.visit-submit {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  margin-top: 40rpx;
  border-radius: 20rpx;
  background: #0B63CE;
  box-shadow: 0 8rpx 20rpx rgba(11, 99, 206, 0.18);
  transition: background-color 0.2s ease, transform 0.2s ease;
}

/* 小程序端由 hover-class 触发，H5 端由 :active 触发 */
.visit-submit--active,
.visit-submit:active {
  background: #0A57B7;
  transform: scale(0.995);
}

.visit-submit-text {
  color: #FFFFFF;
  font-size: 32rpx;
  font-weight: 700;
  letter-spacing: 2rpx;
}

/* ========== 时间选择器 ========== */
.time-mask { position: fixed; inset: 0; z-index: 100; display: flex; align-items: flex-end; background: rgba(0, 0, 0, 0.45); }
.time-sheet { width: 100%; padding-bottom: env(safe-area-inset-bottom); border-radius: 28rpx 28rpx 0 0; background: #fff; }
.time-sheet-head { display: flex; align-items: center; justify-content: space-between; padding: 28rpx 32rpx; border-bottom: 1rpx solid #EEF1F5; }
.time-cancel { font-size: 30rpx; color: #999; }
.time-title { font-size: 30rpx; font-weight: 600; color: #1a1a1a; }
.time-confirm { font-size: 30rpx; font-weight: 600; color: #0B63CE; }
.time-picker-view { width: 100%; height: 440rpx; }
.time-col { line-height: 88rpx; text-align: center; font-size: 30rpx; color: #333; }

/* ========== 宽屏适配 ========== */
@media (min-width: 600px) {
  .visit-body {
    padding: 10px 24px calc(32px + env(safe-area-inset-bottom));
  }
  .visit-head {
    padding: 4px 8px 16px;
  }
  .visit-title {
    font-size: 24px;
  }
  .visit-intro {
    margin-top: 6px;
    font-size: 13px;
  }
  .visit-card {
    margin-bottom: 14px;
    border-radius: 12px;
  }
  .visit-row {
    min-height: 54px;
    padding: 0 16px;
  }
  .visit-row--stack {
    padding: 14px 16px;
    gap: 8px;
  }
  .visit-row-label {
    font-size: 15px;
  }
  .visit-required {
    font-size: 14px;
  }
  .visit-value,
  .visit-input {
    font-size: 15px;
  }
  .visit-value-empty,
  .visit-placeholder {
    font-size: 14px;
  }
  .visit-input {
    height: 32px;
    margin-left: 12px;
  }
  .visit-textarea {
    min-height: 80px;
    padding: 10px 12px;
    font-size: 14px;
  }
  .visit-note,
  .visit-section-title,
  .visit-section-action,
  .companion-meta {
    font-size: 13px;
  }
  .region-chip {
    padding: 6px 14px;
    font-size: 13px;
  }
  .companion-item {
    padding: 12px 16px;
  }
  .companion-name {
    font-size: 14px;
  }
  .companion-empty {
    padding: 14px;
    font-size: 14px;
  }
  .visit-submit {
    height: 48px;
    margin-top: 24px;
    border-radius: 10px;
  }
  .visit-submit-text {
    font-size: 16px;
  }
  .time-sheet { max-width: 680px; margin: 0 auto; }
  .time-sheet-head { padding: 14px 16px; }
  .time-cancel, .time-title, .time-confirm, .time-col { font-size: 15px; }
  .time-picker-view { height: 220px; }
  .time-col { line-height: 44px; }
}

@media (prefers-reduced-motion: reduce) {
  .visit-submit {
    transition: none;
  }
}
</style>
