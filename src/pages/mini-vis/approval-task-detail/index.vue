<template>
  <view class="at-page">
    <app-nav-bar theme="white" title="审批详情" />

    <view v-if="detailError" class="at-state">
      <text>{{ detailError }}</text>
      <view v-if="taskId" role="button" class="at-retry" @tap="loadDetail">重新加载</view>
    </view>
    <view v-else-if="!loaded" class="at-state">正在加载审批详情…</view>
    <view class="at-scroll" v-if="loaded && hasBiz">
      <!-- 待办信息（§14.2 task） -->
      <view class="at-card">
        <view class="at-card-title">审批信息</view>
        <view class="at-row">
          <text class="at-label">业务类型</text>
          <text class="at-value">{{ bizTypeLabel }}</text>
        </view>
        <view class="at-row">
          <text class="at-label">当前节点</text>
          <text class="at-value">{{ task.currentNodeName }}</text>
        </view>
        <view class="at-row">
          <text class="at-label">发起时间</text>
          <text class="at-value">{{ task.submitTime }}</text>
        </view>
      </view>

      <!-- 预约审批：只返回 appointment / visitors / regions -->
      <view class="at-card" v-if="businessType === 'APPOINTMENT' && appointment">
        <view class="at-card-title">预约信息</view>
        <view class="at-row">
          <text class="at-label">预约单号</text>
          <text class="at-value">{{ appointment.appointmentNo }}</text>
        </view>
        <view class="at-row">
          <text class="at-label">预约状态</text>
          <app-status-tag domain="appointment" :value="appointment.appointmentStatus" />
        </view>
        <view class="at-row" v-if="appointment.host">
          <text class="at-label">被访人</text>
          <text class="at-value">{{ appointment.host.hostName }}<text v-if="appointment.host.deptName" class="at-sub"> · {{ appointment.host.deptName }}</text></text>
        </view>
        <view class="at-row">
          <text class="at-label">访问时间</text>
          <text class="at-value">{{ appointment.visitStartTime }} ~ {{ appointment.visitEndTime }}</text>
        </view>
        <view class="at-row">
          <text class="at-label">访问事由</text>
          <text class="at-value">{{ appointment.visitPurpose }}</text>
        </view>
        <view class="at-row" v-if="regionNames">
          <text class="at-label">访问区域</text>
          <text class="at-value">{{ regionNames }}</text>
        </view>
      </view>

      <!-- 访客明细 -->
      <view class="at-card" v-if="visitors.length">
        <view class="at-card-title">访客明细</view>
        <view class="at-visitor" v-for="(v, i) in visitors" :key="i">
          <view class="at-row">
            <text class="at-label">姓名</text>
            <text class="at-value">{{ v.visitorName }}<text v-if="v.isPrimary === '1'" class="at-sub"> · 主访客</text></text>
          </view>
          <view class="at-row" v-if="v.visitorType">
            <text class="at-label">类型</text>
            <text class="at-value">{{ visitorTypeLabel(v.visitorType) }}</text>
          </view>
          <view class="at-row" v-if="v.phone">
            <text class="at-label">手机号</text>
            <text class="at-value">{{ v.phone }}</text>
          </view>
          <view class="at-row" v-if="v.companyName">
            <text class="at-label">企业</text>
            <text class="at-value">{{ v.companyName }}</text>
          </view>
          <view class="at-row" v-if="v.carNo">
            <text class="at-label">车牌</text>
            <text class="at-value">{{ v.carNo }}</text>
          </view>
        </view>
      </view>

      <!-- 现场登记审批：只返回 register -->
      <view class="at-card" v-if="businessType === 'REGISTER' && register">
        <view class="at-card-title">登记信息</view>
        <view class="at-row">
          <text class="at-label">登记单号</text>
          <text class="at-value">{{ register.registerNo }}</text>
        </view>
        <view class="at-row">
          <text class="at-label">登记状态</text>
          <app-status-tag domain="register" :value="register.registerStatus" />
        </view>
        <view class="at-row" v-if="register.registerSource">
          <text class="at-label">登记来源</text>
          <text class="at-value">{{ registerSourceLabel(register.registerSource) }}</text>
        </view>
        <view class="at-row">
          <text class="at-label">访客</text>
          <text class="at-value">{{ register.visitorName }}</text>
        </view>
        <view class="at-row" v-if="register.phone">
          <text class="at-label">手机号</text>
          <text class="at-value">{{ register.phone }}</text>
        </view>
        <view class="at-row" v-if="register.companyName">
          <text class="at-label">企业</text>
          <text class="at-value">{{ register.companyName }}</text>
        </view>
        <view class="at-row" v-if="register.carNo">
          <text class="at-label">车牌</text>
          <text class="at-value">{{ register.carNo }}</text>
        </view>
        <view class="at-row">
          <text class="at-label">被访人</text>
          <text class="at-value">{{ register.hostName }}<text v-if="register.hostDeptName" class="at-sub"> · {{ register.hostDeptName }}</text></text>
        </view>
        <view class="at-row" v-if="register.planEndTime">
          <text class="at-label">计划离开</text>
          <text class="at-value">{{ register.planEndTime }}</text>
        </view>
        <view class="at-row" v-if="register.checkinTime">
          <text class="at-label">签到时间</text>
          <text class="at-value">{{ register.checkinTime }}</text>
        </view>
        <view class="at-row" v-if="register.checkoutTime">
          <text class="at-label">签离时间</text>
          <text class="at-value">{{ register.checkoutTime }}</text>
        </view>
      </view>

      <!-- 审批轨迹（§14.2 history） -->
      <view class="at-card" v-if="history.length">
        <view class="at-card-title">审批轨迹</view>
        <view class="at-his" v-for="(h, i) in history" :key="i">
          <view class="at-his-top">
            <text class="at-his-node">{{ h.nodeName || h.targetNodeName }}</text>
            <text class="at-his-status">{{ flowStatusLabel(h.flowStatus) }}</text>
          </view>
          <view class="at-his-sub" v-if="h.approverName">办理人：{{ h.approverName }}</view>
          <view class="at-his-sub" v-if="h.remark">意见：{{ h.remark }}</view>
          <view class="at-his-sub" v-if="h.finishTime">时间：{{ h.finishTime }}</view>
        </view>
      </view>
    </view>

    <view v-if="loaded && !hasBiz" class="at-empty">
      <text>该任务已办理或无权限查看</text>
    </view>

    <!-- 办理按钮（仅待办可操作，§14.3/§14.4） -->
    <view class="at-foot" v-if="loaded && actionable && hasBiz">
      <view class="at-btn at-btn--reject" @tap="openAction('reject')">
        <text class="at-btn-text">驳回</text>
      </view>
      <view class="at-btn at-btn--approve" @tap="openAction('approve')">
        <text class="at-btn-text">通过</text>
      </view>
    </view>

    <!-- 审批意见弹窗 -->
    <view v-if="action" class="at-mask" @tap="closeAction">
      <view class="at-modal" @tap.stop>
        <view class="at-modal-title">{{ action === 'approve' ? '通过审批' : '驳回审批' }}</view>
        <textarea
          class="at-modal-textarea"
          :placeholder="action === 'approve' ? '请输入审批意见（可为空）' : '请输入驳回原因（必填）'"
          placeholder-class="at-modal-ph"
          v-model="remark"
          maxlength="255"
        />
        <view class="at-modal-btns">
          <view class="at-modal-btn at-modal-btn--cancel" @tap="closeAction">取消</view>
          <view class="at-modal-btn at-modal-btn--ok" @tap="confirmAction">确认</view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getApprovalTaskDetail, approveApprovalTask, rejectApprovalTask, isStaff } from '@/api/visitor'
import { hideLoading, showLoading } from '@/composables/use-loading'
import {
  registerSourceLabel,
  visitorTypeLabel
} from '@/utils/visitor'

const taskId = ref('')
const loaded = ref(false)
const task = ref({})
const businessType = ref('')
const appointment = ref(null)
const register = ref(null)
const visitors = ref([])
const regions = ref([])
const history = ref([])
const actionable = ref(false)
const detailError = ref('')
const detailLoading = ref(false)
const action = ref('')
const remark = ref('')

const bizTypeLabel = computed(() => {
  return businessType.value === 'REGISTER' ? '现场登记审批' : '预约审批'
})

const hasBiz = computed(() => {
  return !!(appointment.value || register.value)
})

const regionNames = computed(() => {
  if (!regions.value || !regions.value.length) return ''
  return regions.value.map((r) => r.regionName).join('、')
})

onLoad((options) => {
  if (!isStaff()) {
    uni.showToast({ title: '该页面仅员工账号可查看', icon: 'none' })
    setTimeout(() => uni.reLaunch({ url: '/pages/mini-vis/index' }), 800)
    return
  }
  taskId.value = (options && (options.taskId || options.id)) || ''
  loadDetail()
})

function flowStatusLabel(v) {
  if (v === 'pass') return '已通过'
  if (v === 'back') return '已驳回'
  return v || ''
}

async function loadDetail() {
  if (detailLoading.value) return
  detailError.value = ''
  loaded.value = false
  actionable.value = false
  if (!taskId.value) { detailError.value = '审批信息不可用，请返回列表重新选择'; return }
  detailLoading.value = true
  try {
    const res = await getApprovalTaskDetail(taskId.value)
    const d = (res && res.data) || {}
    task.value = d.task || {}
    history.value = d.history || []
    appointment.value = d.appointment || null
    register.value = d.register || null
    businessType.value =
      task.value.businessType || d.businessType || (register.value ? 'REGISTER' : 'APPOINTMENT')
    visitors.value = d.visitors || (appointment.value && appointment.value.visitors) || []
    regions.value =
      d.regions ||
      (appointment.value && appointment.value.regions) ||
      (register.value && register.value.regions) ||
      []
    actionable.value = task.value.actionable !== false
    loaded.value = true
    if (!hasBiz.value) detailError.value = '审批详情不存在或当前账号无法查看'
  } catch (e) {
    detailError.value = '审批详情加载失败，请检查网络后重试'
  } finally {
    detailLoading.value = false
  }
}

function openAction(type) {
  action.value = type
  remark.value = ''
}

function closeAction() {
  action.value = ''
  remark.value = ''
}

async function confirmAction() {
  const type = action.value
  const remarkText = (remark.value || '').trim()
  if (type === 'reject' && !remarkText) {
    uni.showToast({ title: '请输入驳回原因', icon: 'none' })
    return
  }
  showLoading({ title: '提交中...', mask: true })
  try {
    if (type === 'approve') {
      await approveApprovalTask(taskId.value, { remark: remarkText })
    } else {
      await rejectApprovalTask(taskId.value, { remark: remarkText })
    }
    hideLoading()
    uni.showToast({ title: type === 'approve' ? '已通过' : '已驳回', icon: 'success' })
    action.value = ''
    uni.$emit('approvalTaskHandled')
    setTimeout(() => uni.navigateBack({ delta: 1 }), 800)
  } catch (e) {
    hideLoading()
  }
}
</script>


<style scoped>
.at-state { padding: 120rpx 24rpx; text-align: center; color: #657287; }
.at-retry { padding: 24rpx; color: #0b63ce; }
.at-scroll { max-width: 720px; margin: 0 auto; box-sizing: border-box; }
.at-value { min-width: 0; overflow-wrap: anywhere; }
.at-page { min-height: 100vh; background: #F4F7FA; padding-bottom: 160rpx; box-sizing: border-box; }


.at-scroll { padding: 24rpx 24rpx 48rpx; }
.at-card { background: #fff; border-radius: 24rpx; padding: 28rpx 24rpx; margin-bottom: 24rpx; box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.06); }
.at-card-title { font-size: 28rpx; font-weight: 700; color: #1A1D28; margin-bottom: 20rpx; padding-left: 16rpx; border-left: 6rpx solid #0B63CE; }
.at-row { display: flex; align-items: center; margin-bottom: 16rpx; }
.at-label { width: 160rpx; font-size: 25rpx; color: #9AA3AF; flex-shrink: 0; }
.at-value { font-size: 25rpx; color: #1A1D28; flex: 1; }
.at-sub { color: #B0B7C3; font-size: 22rpx; }
.at-visitor { padding: 18rpx 0; border-top: 1rpx solid #F2F4F7; }
.at-visitor:first-of-type { border-top: none; padding-top: 0; }

.at-his { padding: 18rpx 0; border-top: 1rpx solid #F2F4F7; }
.at-his:first-of-type { border-top: none; padding-top: 0; }
.at-his-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10rpx; }
.at-his-node { font-size: 26rpx; color: #1A1D28; font-weight: 600; }
.at-his-status { font-size: 24rpx; color: #0B63CE; font-weight: 600; }
.at-his-sub { font-size: 24rpx; color: #9AA3AF; margin-bottom: 4rpx; }

.at-empty { text-align: center; color: #B0B7C3; padding-top: 200rpx; font-size: 28rpx; }

.at-foot { position: fixed; left: 0; right: 0; bottom: 0; display: flex; padding: 20rpx 24rpx; padding-bottom: calc(20rpx + env(safe-area-inset-bottom)); background: #fff; box-shadow: 0 -4rpx 20rpx rgba(17, 45, 78, 0.08); }
.at-btn { flex: 1; height: 92rpx; border-radius: 46rpx; display: flex; align-items: center; justify-content: center; }
.at-btn--reject { margin-right: 20rpx; background: #FFEBEE; }
.at-btn--reject .at-btn-text { color: #FF5252; }
.at-btn--approve { background: linear-gradient(135deg, #0B63CE, #4DA8E5); box-shadow: 0 8rpx 24rpx rgba(11, 99, 206, 0.24); }
.at-btn--approve .at-btn-text { color: #fff; }
.at-btn-text { font-size: 30rpx; font-weight: 600; }

.at-mask { position: fixed; left: 0; right: 0; top: 0; bottom: 0; background: rgba(17, 38, 64, 0.45); display: flex; align-items: center; justify-content: center; z-index: 30; }
.at-modal { width: 600rpx; max-height: calc(100vh - 32px); overflow-y: auto; box-sizing: border-box; background: #fff; border-radius: 28rpx; padding: 36rpx 32rpx; box-shadow: 0 12rpx 40rpx rgba(17, 45, 78, 0.12); }
.at-modal-title { font-size: 30rpx; font-weight: 700; color: #1A1D28; text-align: center; margin-bottom: 24rpx; }
.at-modal-textarea { width: 100%; height: 180rpx; background: #F4F7FA; border-radius: 16rpx; padding: 20rpx; font-size: 26rpx; color: #1A1D28; box-sizing: border-box; }
.at-modal-ph { color: #B0B7C3; }
.at-modal-btns { display: flex; margin-top: 28rpx; }
.at-modal-btn { flex: 1; height: 84rpx; border-radius: 42rpx; display: flex; align-items: center; justify-content: center; font-size: 28rpx; }
.at-modal-btn--cancel { background: #F4F7FA; color: #7A869A; margin-right: 20rpx; }
.at-modal-btn--ok { background: linear-gradient(135deg, #0B63CE, #4DA8E5); color: #fff; }

/* Light surface and readable secondary information. */
.at-card { border: 1rpx solid #e5ebf2; border-radius: 16rpx; box-shadow: none; } .at-label { color: #596a7d; }
@media (min-width: 600px) and (max-width: 1023px) {
  .at-scroll { padding: 12px 12px 24px; }
  .at-card { border-radius: 8px; padding: 14px 12px; margin-bottom: 12px; }
  .at-card-title { font-size: 14px; margin-bottom: 10px; padding-left: 8px; border-left-width: 3px; }
  .at-row { margin-bottom: 8px; }
  .at-row :deep(.app-status-tag) { font-size: 11px; padding: 3px 9px; }
  .at-label { width: 80px; font-size: 12.5px; }
  .at-value { font-size: 12.5px; }
  .at-sub { font-size: 11px; }
  .at-visitor, .at-his { padding: 9px 0; }
  .at-his-top { margin-bottom: 5px; }
  .at-his-node { font-size: 13px; }
  .at-his-status, .at-his-sub { font-size: 12px; }
  .at-empty { padding-top: 100px; font-size: 14px; }
  .at-state { padding: 60px 12px; }
  .at-retry { padding: 12px; }
}
</style>
