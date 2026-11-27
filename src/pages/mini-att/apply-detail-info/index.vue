<template>
  <view class="dinfo-page">
    <app-nav-bar theme="white" title="申请详情" />

    <view class="dinfo-body">
      <view v-if="loading" class="dinfo-loading">加载中...</view>
      <view v-else-if="loadError" class="dinfo-loading"><text>申请详情加载失败</text><view class="dinfo-retry" role="button" @tap="loadDetail">重新加载</view></view>
      <view v-else-if="!detail" class="dinfo-loading">申请信息不可用，请返回列表重新选择</view>

      <template v-else>
        <!-- 基本信息卡片 -->
        <app-card class="dinfo-card">
          <view class="dinfo-card-top">
            <view class="dinfo-type-tag" :class="'tag-' + detail.typeName">{{ detail.typeLabel }}</view>
            <view class="dinfo-status" :class="detail.status === 'pending' ? 'status-pending' : 'status-done'">{{ detail.statusLabel || detail.status }}</view>
          </view>
          <view class="dinfo-row" v-if="detail.applicationNo">
            <text class="dinfo-label">单号</text>
            <text class="dinfo-value">{{ detail.applicationNo }}</text>
          </view>
          <view class="dinfo-row" v-if="detail.leaveTypeName">
            <text class="dinfo-label">假期类型</text>
            <text class="dinfo-value">{{ detail.leaveTypeName }}</text>
          </view>
          <!-- 业务字段（以表单 formFields 为准） -->
          <view class="dinfo-row" v-for="(r, i) in businessRows" :key="i">
            <text class="dinfo-label">{{ r.label }}</text>
            <text class="dinfo-value">{{ r.value }}</text>
          </view>
          <view class="dinfo-row" v-if="detail.clockType">
            <text class="dinfo-label">打卡类型</text>
            <text class="dinfo-value">{{ clockTypeLabel(detail.clockType) }}</text>
          </view>
          <view class="dinfo-row" v-if="detail.destination">
            <text class="dinfo-label">目的地</text>
            <text class="dinfo-value">{{ detail.destination }}</text>
          </view>
          <view class="dinfo-row" v-if="detail.remark">
            <text class="dinfo-label">备注</text>
            <text class="dinfo-value">{{ detail.remark }}</text>
          </view>
          <view class="dinfo-row" v-if="detail.rejectReason">
            <text class="dinfo-label">拒绝原因</text>
            <text class="dinfo-value dinfo-reject">{{ detail.rejectReason }}</text>
          </view>
          <!-- 附件：formFields 中 type=image/file 且 value 有值时生成查看按钮，点击全屏看照片 -->
          <view class="dinfo-row dinfo-row--attach" v-if="attachmentItems.length">
            <text class="dinfo-label">附件</text>
            <view class="dinfo-attachments">
              <view
                v-for="(att, i) in attachmentItems"
                :key="i"
                class="dinfo-attach-btn"
                @tap="onViewAttachment(att)"
              >
                <app-svg name="paperclip" size="28rpx" />
                <text class="dinfo-attach-btn-text">{{ attachmentItems.length > 1 ? '查看附件' + (i + 1) : '查看附件' }}</text>
              </view>
            </view>
          </view>
          <view class="dinfo-row">
            <text class="dinfo-label">提交时间</text>
            <text class="dinfo-value">{{ detail.applyTime }}</text>
          </view>
        </app-card>

        <!-- 流程信息 -->
        <app-card class="dinfo-card" v-if="detail.workflowInfo" title="流程信息">
          <view class="dinfo-row" v-for="(v, k) in detail.workflowInfo" :key="k">
            <text class="dinfo-label">{{ k }}</text>
            <text class="dinfo-value">{{ v }}</text>
          </view>
        </app-card>

        <!-- 审批历史 -->
        <app-card class="dinfo-card" v-if="detail.approvalHistory && detail.approvalHistory.length > 0" title="审批记录">
          <view v-for="(ah, i) in detail.approvalHistory" :key="i" class="dinfo-history">
            <view class="dinfo-history-node">{{ ah.nodeName }}</view>
            <view class="dinfo-history-info">
              <text class="dinfo-history-name">{{ ah.approverName }}</text>
              <text class="dinfo-history-time">{{ ah.time }}</text>
            </view>
            <text class="dinfo-history-status" :class="ah.status === '已通过' ? 'status-done' : 'status-pending'">{{ ah.status }}</text>
          </view>
        </app-card>
      </template>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import config from '@/config'
import { getApplyDetail } from '@/api/attendance/apply'
import { getEmployeeId } from '@/utils/common'
import { buildBizRows, isFileField } from '@/utils/application'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const employeeId = computed(() => getEmployeeId(userStore.id))

const loading = ref(true)
const loadError = ref(false)
const applyId = ref('')
const detail = ref(null)

const businessRows = computed(() => buildBizRows(detail.value))

const attachmentList = computed(() => {
  const raw = detail.value && detail.value.attachments
  if (!raw) return []
  let arr = []
  if (Array.isArray(raw)) {
    arr = raw
  } else if (typeof raw === 'string') {
    const s = raw.trim()
    if (s.charAt(0) === '[') {
      try { arr = JSON.parse(s) } catch (e) { arr = [s] }
    } else {
      arr = s.split(',').filter(Boolean)
    }
  }
  return arr
    .map(x => (typeof x === 'string' ? x : (x && (x.url || x.path || x.fileName)) || ''))
    .filter(Boolean)
})

const attachmentItems = computed(() => {
  const out = []
  const seen = {}
  const push = (u) => {
    const full = fullUrl(u)
    if (!full || seen[full]) return
    seen[full] = true
    out.push({ url: full })
  }
  const fields = (detail.value && detail.value.formFields) || []
  fields.forEach((f) => {
    if (isFileField(f) && f.value) push(f.value)
  })
  attachmentList.value.forEach((u) => push(u))
  return out
})

onLoad((options) => {
  applyId.value = (options && options.id) || ''
  loadDetail()
})

function clockTypeLabel(t) {
  return t === 'check_in' ? '上班' : (t === 'check_out' ? '下班' : (t || ''))
}

function fullUrl(u) {
  const s = String(u || '').trim()
  if (!s) return ''
  if (/^(https?:)?\/\//i.test(s) || /^data:/i.test(s)) return s
  return config.baseUrl.replace(/\/+$/, '') + (s.charAt(0) === '/' ? s : '/' + s)
}

function onViewAttachment(att) {
  const urls = attachmentItems.value.map(x => x.url)
  if (!urls.length) return
  uni.previewImage({
    urls: urls,
    current: (att && att.url) || urls[0]
  })
}

async function loadDetail() {
  if (!applyId.value) { loading.value = false; return }
  if (loading.value && loadError.value) return
  loading.value = true
  loadError.value = false
  detail.value = null
  try {
    const res = await getApplyDetail(applyId.value, { employeeId: employeeId.value })
    if (!res || res.code !== 200 || !res.data || typeof res.data !== 'object' || Array.isArray(res.data)) throw new Error('invalid detail')
    detail.value = res.data
  } catch (e) {
    loadError.value = true
  } finally {
    loading.value = false
  }
}

</script>

<style scoped>
.dinfo-page { min-height: 100vh; background: #F4F7FA; }

.dinfo-body { padding: 24rpx 24rpx 48rpx; }
.dinfo-loading { text-align: center; color: #596a7d; padding-top: 200rpx; font-size: 28rpx; }
/* 卡片外观由 app-card 提供，这里只控卡片间距 */
.dinfo-card { margin-bottom: 24rpx; }
.dinfo-card-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20rpx; }
.dinfo-type-tag { font-size: 22rpx; padding: 6rpx 18rpx; border-radius: 8rpx; color: #fff; }
.tag-1 { background: #FF9800; }
.tag-2 { background: #0B63CE; }
.tag-3 { background: #FF5252; }
.tag-4 { background: #9C27B0; }
.tag-5 { background: #4CAF50; }
.dinfo-status { font-size: 22rpx; padding: 6rpx 18rpx; border-radius: 999rpx; }
.status-pending { background: #FFF3E0; color: #FF9800; }
.status-done { background: #E8F5E9; color: #22C55E; }
.dinfo-row { display: flex; margin-bottom: 14rpx; }
.dinfo-label { width: 160rpx; font-size: 25rpx; color: #9AA3AF; flex-shrink: 0; }
.dinfo-value { font-size: 25rpx; color: #1A1D28; flex: 1; }
/* 附件查看按钮 */
.dinfo-row--attach { align-items: flex-start; }
.dinfo-attachments { flex: 1; display: flex; flex-wrap: wrap; gap: 16rpx; }
.dinfo-attach-btn { display: flex; align-items: center; padding: 12rpx 26rpx; border-radius: 999rpx; background: rgba(11, 99, 206, 0.08); }
.dinfo-attach-btn:active { opacity: 0.7; }
.dinfo-attach-btn-text { font-size: 24rpx; color: #0B63CE; font-weight: 600; }
.dinfo-reject { color: #FF5252; }
.dinfo-history { display: flex; align-items: center; padding: 18rpx 0; border-bottom: 1rpx solid #F2F4F7; }
.dinfo-history:last-child { border-bottom: none; }
.dinfo-history-node { font-size: 25rpx; color: #0B63CE; width: 200rpx; flex-shrink: 0; font-weight: 600; }
.dinfo-history-info { flex: 1; }
.dinfo-history-name { display: block; font-size: 25rpx; color: #1A1D28; }
.dinfo-history-time { display: block; font-size: 22rpx; color: #B0B7C3; margin-top: 6rpx; }
.dinfo-history-status { font-size: 22rpx; padding: 6rpx 16rpx; border-radius: 999rpx; }

/* Light surface and readable secondary information. */
.dinfo-card { border: 1rpx solid #e5ebf2; border-radius: 16rpx; box-shadow: none; } .dinfo-label { color: #596a7d; }
</style>

<style scoped>
.dinfo-body { box-sizing: border-box; width: 100%; max-width: 720px; margin: 0 auto; }
.dinfo-value, .dinfo-history-info { min-width: 0; overflow-wrap: anywhere; word-break: break-word; }
.dinfo-history { flex-wrap: wrap; gap: 8rpx; }
.dinfo-retry { padding: 24rpx; color: #0b63ce; }
@media (min-width: 600px) {
  .dinfo-body { padding: 12px 12px 24px; }
  .dinfo-loading { padding-top: 100px; font-size: 14px; }
  .dinfo-retry { padding: 12px; }
  .dinfo-card { margin-bottom: 12px; }
  .dinfo-card :deep(.app-card__body) { padding: 14px !important; }
  .dinfo-card-top { margin-bottom: 10px; }
  .dinfo-type-tag, .dinfo-status { font-size: 11px; padding: 3px 9px; }
  .dinfo-row { margin-bottom: 7px; }
  .dinfo-label { width: 80px; font-size: 12.5px; }
  .dinfo-value { font-size: 12.5px; }
  .dinfo-attachments { gap: 8px; }
  .dinfo-attach-btn { padding: 6px 13px; }
  .dinfo-attach-btn-text { font-size: 12px; }
  .dinfo-history { padding: 9px 0; gap: 4px; }
  .dinfo-history-node { width: 100px; font-size: 12.5px; }
  .dinfo-history-name { font-size: 12.5px; }
  .dinfo-history-time, .dinfo-history-status { font-size: 11px; }
}
</style>
