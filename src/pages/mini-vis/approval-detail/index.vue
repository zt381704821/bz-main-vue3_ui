<template>
  <view class="gd-page">
    <app-nav-bar theme="white" title="预约详情" />

    <view v-if="loadingDetail" class="gd-state">正在加载预约详情…</view>
    <view v-else-if="detailError" class="gd-state">
      <text>{{ detailError }}</text>
      <view v-if="id" class="gd-retry" role="button" @tap="loadDetail">重新加载</view>
    </view>
    <view v-if="loaded" class="gd-scroll">
      <!-- 基础信息 -->
      <view class="gd-card">
        <view class="gd-card-title">预约信息</view>
        <view class="gd-row"><text class="gd-label">预约单号</text><text class="gd-value">{{ detail.appointmentNo }}</text></view>
        <view class="gd-row">
          <text class="gd-label">预约状态</text>
          <app-status-tag class="gd-tag" domain="appointment" :value="detail.appointmentStatus" />
          <app-status-tag class="gd-tag" domain="approval" :value="detail.approvalStatus" />
        </view>
        <view class="gd-row" v-if="detail.credentialStatus"><text class="gd-label">凭证状态</text><text class="gd-value">{{ detail.credentialStatus }}</text></view>
        <view class="gd-row"><text class="gd-label">申请来源</text><text class="gd-value">{{ applySourceLabel(detail.applySource) }}</text></view>
        <view class="gd-row"><text class="gd-label">访问时间</text><text class="gd-value">{{ detail.visitStartTime }} ~ {{ detail.visitEndTime }}</text></view>
        <view class="gd-row"><text class="gd-label">访问事由</text><text class="gd-value">{{ detail.visitPurpose }}</text></view>
      </view>

      <!-- 被访人 -->
      <view class="gd-card">
        <view class="gd-card-title">被访人</view>
        <view class="gd-row"><text class="gd-label">姓名</text><text class="gd-value">{{ detail.host && detail.host.hostName }}</text></view>
        <view class="gd-row" v-if="detail.host && detail.host.hostCode"><text class="gd-label">工号</text><text class="gd-value">{{ detail.host.hostCode }}</text></view>
        <view class="gd-row" v-if="detail.host && detail.host.deptName"><text class="gd-label">部门</text><text class="gd-value">{{ detail.host.deptName }}</text></view>
        <view class="gd-row" v-if="detail.host && detail.host.phone"><text class="gd-label">联系电话</text><text class="gd-value">{{ detail.host.phone }}</text></view>
        <view class="gd-row" v-if="detail.host && detail.host.approvalMode"><text class="gd-label">审批方式</text><text class="gd-value">{{ approvalModeLabel(detail.host.approvalMode) }}</text></view>
      </view>

      <!-- 访问区域 -->
      <view class="gd-card" v-if="detail.regions && detail.regions.length">
        <view class="gd-card-title">访问区域</view>
        <view class="region-chips">
          <text class="region-chip" v-for="rg in detail.regions" :key="rg.regionId">{{ rg.regionName }}</text>
        </view>
      </view>

      <!-- 访客明细 -->
      <view class="gd-card">
        <view class="gd-card-title">访客明细</view>
        <view class="gd-guest-card" v-for="(v, vi) in detail.visitors" :key="vi">
          <view class="gd-guest-name">
            {{ v.visitorName }}
            <text class="gd-guest-badge" v-if="v.isPrimary === '1'">主访客</text>
          </view>
          <view class="gd-guest-meta">类型：{{ visitorTypeLabel(v.visitorType) }}</view>
          <view class="gd-guest-meta" v-if="v.phone">手机号：{{ v.phone }}</view>
          <view class="gd-guest-meta">证件：{{ idTypeLabel(v.idType) }} {{ v.idNo }}</view>
          <view class="gd-qr-btn" v-if="checkedIn && v.idNo" hover-class="gd-qr-btn--hover" hover-stay-time="80" @tap="openQr(v)">
            <view class="gd-qr-icon"></view>
            <text class="gd-qr-btn-text">查看二维码</text>
          </view>
        </view>
      </view>

      <!-- 登记摘要 -->
      <view class="gd-card" v-if="detail.register">
        <view class="gd-card-title">登记摘要</view>
        <view class="gd-row"><text class="gd-label">登记状态</text><app-status-tag domain="register" :value="detail.register.registerStatus" /></view>
        <view class="gd-row" v-if="detail.register.checkinTime"><text class="gd-label">签到时间</text><text class="gd-value">{{ detail.register.checkinTime }}</text></view>
        <view class="gd-row" v-if="detail.register.checkoutTime"><text class="gd-label">签离时间</text><text class="gd-value">{{ detail.register.checkoutTime }}</text></view>
      </view>
    </view>

    <!-- 操作区 -->
    <view class="gd-foot" v-if="loaded && canCancel">
      <view class="gd-cancel-btn" @tap="openCancel">
        <text class="gd-cancel-text">取消预约</text>
      </view>
    </view>

    <!-- 取消原因弹窗 -->
    <view v-if="showCancel" class="gd-mask" @tap="closeCancel">
      <view class="gd-modal" @tap.stop>
        <view class="gd-modal-title">取消预约</view>
        <textarea class="gd-modal-textarea" placeholder="请输入取消原因" placeholder-class="gd-modal-ph" v-model="cancelReason" />
        <view class="gd-modal-btns">
          <view class="gd-modal-btn gd-modal-btn--cancel" @tap="closeCancel">暂不</view>
          <view class="gd-modal-btn gd-modal-btn--ok" @tap="confirmCancel">确认取消</view>
        </view>
      </view>
    </view>

    <!-- 二维码弹窗 -->
    <view v-if="showQr" class="gd-mask" @tap="closeQr">
      <view class="gd-modal gd-qr-modal" @tap.stop>
        <view class="gd-qr-head">
          <text class="gd-qr-head-title">访客二维码</text>
          <view class="gd-qr-close" hover-class="gd-qr-close--hover" hover-stay-time="80" @tap="closeQr">
            <text class="gd-qr-close-x">&#215;</text>
          </view>
        </view>
        <view class="gd-qr-name" v-if="qrVisitor">{{ qrVisitor.visitorName }}</view>
        <view class="gd-qr-box">
          <canvas canvas-id="visitorQrcode" class="gd-qr-canvas" :style="{ width: qrSize + 'px', height: qrSize + 'px' }" />
        </view>
        <view class="gd-qr-tip" v-if="qrVisitor">{{ qrVisitor.idNo }}</view>
        <view class="gd-qr-foot">
          <view class="gd-qr-close-btn" hover-class="gd-qr-close-btn--hover" hover-stay-time="80" @tap="closeQr">
            <text class="gd-qr-close-btn-text">关闭</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, nextTick } from 'vue'
import { onLoad, onUnload } from '@dcloudio/uni-app'
import { getAppointmentDetail, cancelAppointment, wxLoginCode, isStaff } from '@/api/visitor'
import {
  approvalModeLabel, applySourceLabel, visitorTypeLabel, idTypeLabel
} from '@/utils/visitor'
import { STATUS_CHECKED_IN } from '@/utils/visitor'
import { drawQrCode } from '@/utils/qrcode-canvas'
import { hideLoading, showLoading } from '@/composables/use-loading'

const id = ref('')
const detail = ref({})
const loaded = ref(false)
const loadingDetail = ref(false)
const detailError = ref('')
const canCancel = ref(false)
const showCancel = ref(false)
const cancelReason = ref('')
const showQr = ref(false)
const qrVisitor = ref(null)
const qrSize = ref(200)
let qrDrawTimer = null

const checkedIn = computed(() => {
  return String(detail.value.appointmentStatus) === STATUS_CHECKED_IN
})

onLoad((options) => {
  const sys = uni.getSystemInfoSync()
  qrSize.value = Math.floor(((sys.windowWidth || 375) / 750) * 440)
  id.value = options.id
  loadDetail()
  uni.onWindowResize(onQrResize)
})

onUnload(() => {
  clearTimeout(qrDrawTimer)
  uni.offWindowResize(onQrResize)
})

async function loadDetail() {
  if (loadingDetail.value) return
  loaded.value = false
  detailError.value = ''
  if (!id.value) {
    detailError.value = '预约信息不可用，请返回列表重新选择'
    return
  }
  loadingDetail.value = true
  try {
    const opts = {}
    if (!isStaff()) opts.wxCode = await wxLoginCode()
    const res = await getAppointmentDetail(id.value, opts)
    const data = (res && res.data) || {}
    if (!data.appointmentId) {
      detailError.value = '预约不存在或当前账号无法查看'
      return
    }
    detail.value = data
    const external = !isStaff()
    canCancel.value = external || (String(data.applySource) === '2')
    loaded.value = true
  } catch (e) {
    detailError.value = '预约详情加载失败，请检查网络后重试'
  } finally {
    loadingDetail.value = false
  }
}

function openCancel() { cancelReason.value = ''; showCancel.value = true }
function closeCancel() { showCancel.value = false }

function openQr(visitor) {
  if (!visitor || !visitor.idNo) { uni.showToast({ title: '无证件号', icon: 'none' }); return }
  qrSize.value = getQrSize()
  qrVisitor.value = visitor
  showQr.value = true
  scheduleQrDraw()
}

function getQrSize() {
  const sys = uni.getSystemInfoSync()
  return Math.floor(Math.min(((sys.windowWidth || 375) / 750) * 440, 260))
}

function onQrResize() {
  if (!showQr.value) return
  const size = getQrSize()
  if (size === qrSize.value) return
  qrSize.value = size
  scheduleQrDraw()
}

function scheduleQrDraw() {
  clearTimeout(qrDrawTimer)
  nextTick(() => {
    if (!showQr.value || !qrVisitor.value) return
    clearTimeout(qrDrawTimer)
    qrDrawTimer = setTimeout(() => {
      if (!showQr.value || !qrVisitor.value) return
      try {
        drawQrCode('visitorQrcode', qrVisitor.value.idNo, qrSize.value, uni.createCanvasContext('visitorQrcode'))
      } catch (e) {
        uni.showToast({ title: '二维码生成失败', icon: 'none' })
      }
    }, 50)
  })
}

function closeQr() { clearTimeout(qrDrawTimer); showQr.value = false; qrVisitor.value = null }

async function confirmCancel() {
  if (!cancelReason.value.trim()) { uni.showToast({ title: '请输入取消原因', icon: 'none' }); return }
  showLoading({ title: '取消中...', mask: true })
  try {
    const opts = {}
    if (!isStaff()) opts.wxCode = await wxLoginCode()
    await cancelAppointment(id.value, { cancelReason: cancelReason.value.trim() }, opts)
    hideLoading()
    uni.showToast({ title: '已取消', icon: 'success' })
    showCancel.value = false
    loadDetail()
  } catch (e) { hideLoading() }
}
</script>


<style scoped>
.gd-page { min-height: 100vh; background: #F4F7FA; padding-bottom: 160rpx; box-sizing: border-box; }


.gd-scroll { padding: 24rpx 24rpx 48rpx; }
.gd-card { background: #fff; border-radius: 24rpx; padding: 28rpx 24rpx; margin-bottom: 24rpx; box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.06); }
.gd-card-title { font-size: 30rpx; font-weight: 700; color: #1A1D28; margin-bottom: 20rpx; display: flex; align-items: center; }
.gd-card-title::before { content: ''; width: 8rpx; height: 30rpx; background: linear-gradient(180deg, #0B63CE, #4DA8E5); border-radius: 4rpx; margin-right: 14rpx; }
.gd-row { display: flex; align-items: center; margin-bottom: 16rpx; }
.gd-label { width: 170rpx; font-size: 25rpx; color: #9AA3AF; flex-shrink: 0; }
.gd-value { font-size: 25rpx; color: #1A1D28; flex: 1; }
.gd-tag { margin-right: 10rpx; }

.region-chips { display: flex; flex-wrap: wrap; gap: 12rpx; }
.region-chip { padding: 10rpx 24rpx; background: #EAF2FF; color: #0B63CE; border-radius: 999rpx; font-size: 24rpx; }

.gd-guest-card { background: #F7F9FC; border-radius: 18rpx; padding: 22rpx; margin-bottom: 14rpx; display: flex; flex-direction: column; }
.gd-guest-name { font-size: 28rpx; font-weight: 600; color: #1A1D28; }
.gd-guest-badge { font-size: 20rpx; color: #fff; background: #0B63CE; border-radius: 999rpx; padding: 4rpx 14rpx; margin-left: 12rpx; }
.gd-guest-meta { font-size: 24rpx; color: #7A869A; margin-top: 8rpx; }
.gd-qr-btn { margin-top: 18rpx; align-self: flex-end; display: inline-flex; align-items: center; padding: 14rpx 32rpx; border-radius: 999rpx; background: linear-gradient(135deg, #0B63CE 0%, #4DA8E5 100%); box-shadow: 0 8rpx 24rpx rgba(11, 99, 206, 0.24); }
.gd-qr-btn--hover { transform: scale(0.96); opacity: 0.88; }
.gd-qr-icon { position: relative; width: 26rpx; height: 26rpx; margin-right: 12rpx; border: 2rpx solid rgba(255,255,255,0.9); border-radius: 6rpx; box-sizing: border-box; }
.gd-qr-icon::before, .gd-qr-icon::after { content: ''; position: absolute; width: 8rpx; height: 8rpx; background: #fff; border-radius: 2rpx; }
.gd-qr-icon::before { left: 3rpx; top: 3rpx; }
.gd-qr-icon::after { right: 3rpx; bottom: 3rpx; }
.gd-qr-btn-text { color: #fff; font-size: 26rpx; font-weight: 600; letter-spacing: 1rpx; }

.gd-foot { position: fixed; left: 0; right: 0; bottom: 0; padding: 16rpx 32rpx; padding-bottom: calc(16rpx + env(safe-area-inset-bottom)); background: #fff; box-shadow: 0 -4rpx 16rpx rgba(0,0,0,0.06); }
.gd-cancel-btn { height: 92rpx; border-radius: 46rpx; background: #FFF0F0; border: 2rpx solid #E64340; display: flex; align-items: center; justify-content: center; }
.gd-cancel-text { color: #E64340; font-size: 30rpx; font-weight: 600; }

.gd-mask { position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 100; display: flex; align-items: center; justify-content: center; }
.gd-modal { width: 80%; background: #fff; border-radius: 20rpx; padding: 40rpx; }
.gd-modal-title { font-size: 32rpx; font-weight: 700; color: #1a1a1a; margin-bottom: 24rpx; text-align: center; }
.gd-modal-textarea { width: 100%; height: 160rpx; background: #F4F7FA; border-radius: 16rpx; padding: 20rpx; font-size: 28rpx; color: #1A1D28; box-sizing: border-box; }
.gd-modal-ph { color: #B0B8C4; }
.gd-modal-btns { display: flex; gap: 24rpx; margin-top: 32rpx; }
.gd-modal-btn { flex: 1; height: 84rpx; border-radius: 42rpx; display: flex; align-items: center; justify-content: center; font-size: 30rpx; }
.gd-modal-btn--cancel { background: #F0F2F5; color: #666; }
.gd-modal-btn--ok { background: #E64340; color: #fff; font-weight: 600; }
.gd-qr-modal { width: 78%; max-height: calc(100vh - 32px); overflow-y: auto; box-sizing: border-box; padding: 30rpx 30rpx 26rpx; border-radius: 28rpx; display: flex; flex-direction: column; align-items: center; }
.gd-qr-head { width: 100%; display: flex; align-items: center; justify-content: center; position: relative; }
.gd-qr-head-title { font-size: 32rpx; font-weight: 700; color: #1a1a1a; }
.gd-qr-close { position: absolute; right: -8rpx; top: -8rpx; width: 56rpx; height: 56rpx; border-radius: 50%; background: #F2F4F7; display: flex; align-items: center; justify-content: center; }
.gd-qr-close--hover { background: #E6E9EE; transform: scale(0.94); }
.gd-qr-close-x { font-size: 34rpx; color: #8A94A6; line-height: 1; }
.gd-qr-name { font-size: 28rpx; color: #333; margin-top: 6rpx; margin-bottom: 20rpx; }
.gd-qr-box { padding: 20rpx; background: #fff; border: 2rpx solid #EEF1F5; border-radius: 20rpx; box-shadow: 0 6rpx 18rpx rgba(11,99,206,0.08); }
.gd-qr-canvas { background: #fff; display: block; }
.gd-qr-tip { margin-top: 20rpx; font-size: 24rpx; color: #999; letter-spacing: 1rpx; }
.gd-qr-foot { width: 100%; margin-top: 28rpx; }
.gd-qr-close-btn { height: 84rpx; border-radius: 42rpx; background: #F0F2F5; display: flex; align-items: center; justify-content: center; }
.gd-qr-close-btn--hover { background: #E6E9EE; transform: scale(0.98); }
.gd-qr-close-btn-text { font-size: 30rpx; color: #666; }


/* Light surface and readable secondary information. */
.gd-card, .gd-guest-card { border: 1rpx solid #e5ebf2; border-radius: 16rpx; box-shadow: none; } .gd-label { color: #596a7d; }

.gd-state { padding: 100rpx 32rpx; text-align: center; color: #596a7d; font-size: 28rpx; line-height: 1.6; }
.gd-retry { display: flex; justify-content: center; align-items: center; min-height: 88rpx; max-width: 240rpx; margin: 24rpx auto 0; border: 1rpx solid #bcd5f3; border-radius: 12rpx; color: #0b63ce; background: #fff; }
@media (min-width: 600px) and (max-width: 1023px) {
  .gd-scroll { padding: 12px 12px 24px; }
  .gd-card { border-radius: 8px; padding: 14px 12px; margin-bottom: 12px; }
  .gd-card-title { font-size: 15px; margin-bottom: 10px; }
  .gd-card-title::before { width: 4px; height: 15px; border-radius: 2px; margin-right: 7px; }
  .gd-row { margin-bottom: 8px; }
  .gd-label { width: 85px; font-size: 12.5px; }
  .gd-value { font-size: 12.5px; }
  .gd-card :deep(.app-status-tag) { padding: 3px 9px; font-size: 11px; }
  .gd-tag { margin-right: 5px; }
  .region-chips { gap: 6px; }
  .region-chip { padding: 5px 12px; font-size: 12px; }
  .gd-guest-card { border-radius: 8px; padding: 11px; margin-bottom: 7px; }
  .gd-guest-name { font-size: 14px; }
  .gd-guest-badge { font-size: 10px; padding: 2px 7px; margin-left: 6px; }
  .gd-guest-meta { font-size: 12px; margin-top: 4px; }
  .gd-state { padding: 50px 16px; font-size: 14px; }
  .gd-retry { min-height: 44px; max-width: 120px; margin-top: 12px; border-radius: 6px; }
}
</style>
