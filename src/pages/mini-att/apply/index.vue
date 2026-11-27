<template>
  <view class="apply-page">
    <app-nav-bar theme="white" :title="pageTitle" />

    <view class="apply-body">
      <view v-if="loading" class="apply-loading">加载中...</view>
      <view v-else-if="loadError" class="apply-loading"><text>申请类型加载失败</text><view class="apply-retry" role="button" @tap="loadTypeInfo">重新加载</view></view>
      <view v-else-if="!typeInfo" class="apply-loading">该申请类型不存在</view>

      <template v-else>
        <!-- 根据 formFields 动态生成表单字段（请假时「请假类型」为 formFields 里的 leaveTypeId 下拉，选项取自 children 假类） -->
        <view v-for="(f, idx) in formFields" :key="f.field || idx" class="apply-section">
          <view class="apply-section-title">
            {{ f.label }}<text v-if="f.required" class="apply-required">*</text>
          </view>

          <!-- textarea：多行文本 -->
          <textarea
            v-if="f.type === 'textarea'"
            class="apply-textarea"
            :data-field="f.field"
            :value="formData[f.field] || ''"
            :placeholder="'请输入' + f.label + (f.required ? '' : '（选填）')"
            placeholder-class="apply-placeholder"
            :maxlength="200"
            :disabled="f.readonly === true"
            @input="onFieldInput"
          />

          <!-- input/text：单行文本；number：数字键盘 -->
          <input
            v-else-if="f.type === 'input' || f.type === 'text' || f.type === 'number'"
            class="apply-input"
            :data-field="f.field"
            :value="formData[f.field] || ''"
            :type="f.type === 'number' ? 'digit' : 'text'"
            :placeholder="'请输入' + f.label"
            placeholder-class="apply-placeholder"
            :disabled="f.readonly === true"
            @input="onFieldInput"
          />

          <!-- select：下拉选择（可带 dict） -->
          <picker
            v-else-if="f.type === 'select'"
            :data-field="f.field"
            :value="selectIndex(f)"
            :range="selectOptions(f)"
            @change="onSelectChange"
          >
            <view class="apply-row apply-row--picker">
              <text :class="formData[f.field] ? 'apply-value' : 'apply-placeholder'">{{ selectText(f) }}</text>
              <text class="apply-arrow">&#8250;</text>
            </view>
          </picker>

          <!-- datetime：年月日时分 多列下拉选择 -->
          <view v-else-if="f.type === 'datetime' || f.type === 'date' || f.type === 'time'">
            <picker
              mode="multiSelector"
              :data-field="f.field"
              :data-type="f.type"
              :value="dtIndexes(f)"
              :range="dtColumns(f)"
              @change="onDtChange"
            >
              <view class="apply-row apply-row--picker">
                <view class="apply-date-value">
                  <app-svg class="apply-date-icon" name="calendar-date" size="32rpx" tone="muted" />
                  <text :class="formData[f.field] ? 'apply-value' : 'apply-placeholder'">{{ formData[f.field] || '请选择' + f.label }}</text>
                </view>
                <text class="apply-arrow">&#8250;</text>
              </view>
            </picker>
          </view>

          <!-- switch：开关（胶囊按钮） -->
          <view v-else-if="f.type === 'switch'" :data-field="f.field" class="apply-switch-row" @tap="onSwitchTap">
            <view class="apply-switch-btn" :class="{ on: !!formData[f.field] }">
              <view class="apply-switch-knob"></view>
            </view>
            <text class="apply-switch-label" :class="{ 'apply-switch-label-on': !!formData[f.field] }">
              {{ formData[f.field] ? '开启' : '关闭' }}
            </text>
          </view>

          <!-- image / file：图片附件（本地转 base64 随提交下发；前端只显示选择状态，不渲染内容） -->
          <view v-else-if="isFileField(f)">
            <view class="apply-file-row">
              <view class="apply-file-btn" :data-field="f.field" @tap="onChooseFile">选择附件</view>
              <text class="apply-file-name" :class="{ 'is-on': !!formData[f.field] }">{{ formData[f.field] ? '已选择' : '未选择' }}</text>
            </view>
            <text class="apply-file-tip">仅支持 jpg / png 格式</text>
            <input
              class="apply-file-desc"
              :data-field="f.field + 'Desc'"
              :value="formData[f.field + 'Desc'] || ''"
              placeholder="请输入附件说明（选填）"
              placeholder-class="apply-placeholder"
              :maxlength="100"
              @input="onFieldInput"
            />
          </view>

          <!-- 其他类型 -->
          <input
            v-else
            class="apply-input"
            :data-field="f.field"
            :value="formData[f.field] || ''"
            :placeholder="'请输入' + f.label"
            placeholder-class="apply-placeholder"
            :disabled="f.readonly === true"
            @input="onFieldInput"
          />
        </view>

        <!-- 提交 -->
        <view class="apply-submit" role="button" :aria-disabled="submitting" @tap="onSubmit">
          <text class="apply-submit-text">{{ submitting ? '提交中…' : '提交申请' }}</text>
        </view>
      </template>
    </view>
  </view>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getDicts } from '@/api/dict'
import { getApplyTypes, submitApply } from '@/api/attendance/apply'
import { getEmployeeId } from '@/utils/common'
import { useUserStore } from '@/stores/user'
import { hideLoading, showLoading, withLoading } from '@/composables/use-loading'
import {
  getImageExtension,
  imagePathToDataUri,
  isSupportedImageExtension
} from '@/utils/image-base64'

const FIELD_ALIAS = {
  remark: 'applyReason',
  reason: 'applyReason',
  signTime: 'clockDatetime',
  clockTime: 'clockDatetime',
  startTime: 'startDatetime',
  beginTime: 'startDatetime',
  endTime: 'endDatetime',
  stopTime: 'endDatetime',
  leaveType: 'leaveTypeId',
  attachment: 'attachments'
}

const userStore = useUserStore()
const employeeId = computed(() => getEmployeeId(userStore.id))

const loading = ref(true)
const loadError = ref(false)
const submitting = ref(false)
const applicationType = ref('')
const typeLabel = ref('申请')
const pageTitle = computed(() => !typeInfo.value ? '申请' : (typeLabel.value.endsWith('申请') ? typeLabel.value : typeLabel.value + '申请'))
const typeInfo = ref(null)
const formFields = ref([])
const formData = reactive({})
const leaveChildren = ref([])
const parentHasFields = ref(false)
const activeLeaveIndex = ref(0)
const isLeave = ref(false)

const activeLeaveType = computed(() => {
  if (!isLeave.value) return null
  const list = leaveChildren.value || []
  const picked = String(formData.leaveTypeId || '')
  const hit = list.find(lt => String(lt.leaveTypeId) === picked)
  if (hit) return hit
  return list[activeLeaveIndex.value] || list[0] || null
})

onLoad((options) => {
  applicationType.value = (options && (options.applicationType || options.type)) || ''
  if (applicationType.value) {
    loadTypeInfo()
  } else {
    loading.value = false
  }
})

function pad(n) { return ('0' + n).slice(-2) }

function setFormField(key, val) {
  formData[key] = val
}

function replaceFormField(idx, next) {
  const list = formFields.value.slice()
  list[idx] = next
  formFields.value = list
}

function loadTypeInfo() {
  loading.value = true
  loadError.value = false
  typeInfo.value = null
  const leave = applicationType.value === 'leave'
  getApplyTypes({
    employeeId: employeeId.value,
    applicationType: applicationType.value,
    tree: leave ? 'true' : 'false'
  }).then(res => {
    loading.value = false
    if (res && res.code === 200 && res.data && res.data.list && res.data.list.length > 0) {
      const typeList = res.data.list
      const matched = typeList.find(t => String(t.applicationType) === String(applicationType.value))
      if (!matched) return
      typeInfo.value = matched
      typeLabel.value = typeInfo.value.applicationTypeLabel || '申请'
      isLeave.value = leave
      leaveChildren.value = leave ? (matched.children || []) : []
      parentHasFields.value = (typeInfo.value.formFields || []).length > 0
      let fields = typeInfo.value.formFields || []
      if (leave && fields.length === 0) {
        const first = (leaveChildren.value || [])[0]
        if (first && (first.formFields || []).length > 0) fields = first.formFields
      }
      formFields.value = normalizeFormFields(fields)
      if (leave) injectLeaveTypeOptions()
      loadDictFields()
      initFormData()
    } else {
      uni.showToast({ title: '未找到该申请类型', icon: 'none' })
    }
  }).catch(() => {
    loading.value = false
    loadError.value = true
  })
}

function injectLeaveTypeOptions() {
  const kids = leaveChildren.value || []
  if (kids.length === 0) return
  const options = kids.map(k => ({
    value: k.leaveTypeId,
    label: k.leaveTypeName || k.categoryName || k.applicationTypeLabel || ''
  }))
  const idx = formFields.value.findIndex(f => String(f.field) === 'leaveTypeId')
  if (idx >= 0) {
    replaceFormField(idx, Object.assign({}, formFields.value[idx], {
      type: 'select',
      required: true,
      options: options
    }))
  } else {
    formFields.value = [{
      field: 'leaveTypeId',
      label: '请假类型',
      type: 'select',
      required: true,
      options: options
    }].concat(formFields.value)
  }
}

function normalizeFormFields(fields) {
  return (fields || []).slice()
}

function clockTypeLabel(t) {
  if (t === 'check_in') return '上班'
  if (t === 'check_out') return '下班'
  return t
}

function loadDictFields() {
  formFields.value.forEach((f, idx) => {
    if (f.type !== 'select' || !f.dict) return
    const applyOptions = (rawList) => {
      const options = (rawList || [])
        .map(o => ({ value: o.dictValue !== undefined ? o.dictValue : o.value, label: clockTypeLabel(o.dictLabel !== undefined ? o.dictLabel : o.label) }))
        .filter(o => o.value !== undefined && o.value !== null && o.value !== '')
      if (!options || options.length === 0) return
      replaceFormField(idx, Object.assign({}, f, { options: options }))
      if (!formData[f.field] && options.length > 0) {
        setFormField(f.field, options[0].value)
      }
    }
    if (typeof f.dict === 'string') {
      getDicts(f.dict).then(res => {
        if (res && res.code === 200 && res.data) {
          const list = Array.isArray(res.data) ? res.data : (res.data.list || [])
          applyOptions(list)
        }
      }).catch(() => {})
    } else if (typeof f.dict === 'object' && f.dict !== null) {
      const list = Object.keys(f.dict).map(k => ({ dictValue: k, dictLabel: f.dict[k] }))
      applyOptions(list)
    }
  })
}

function identityDefaultValue(f) {
  if (!f) return ''
  const field = String(f.field || '')
  const label = String(f.label || '')
  if (field === 'employeeId' || field === 'employee_id' || /工号|员工ID|员工编号|员工号/.test(label)) {
    return employeeId.value !== undefined && employeeId.value !== null && employeeId.value !== '' ? String(employeeId.value) : ''
  }
  if (field === 'pin' || field === 'empNo' || field === 'userNo') {
    return userStore.pin || ''
  }
  if (field === 'name' || field === 'employeeName' || field === 'userName' || /姓名/.test(label)) {
    return userStore.name || userStore.localname || ''
  }
  return ''
}

function initFormData() {
  Object.keys(formData).forEach(k => { delete formData[k] })
  formFields.value.forEach(f => {
    if (f.type === 'switch') {
      setFormField(f.field, 0)
    } else if (f.type === 'select' && f.options && f.options.length > 0) {
      setFormField(f.field, f.options[0].value)
    } else if (isFileField(f)) {
      setFormField(f.field, '')
      setFormField(f.field + 'Desc', '')
    } else {
      const auto = identityDefaultValue(f)
      const dv = (f.value !== undefined && f.value !== null && f.value !== '') ? f.value
        : ((f.defaultValue !== undefined && f.defaultValue !== null) ? f.defaultValue : '')
      setFormField(f.field, auto !== '' ? auto : dv)
    }
  })
}

function selectOptions(f) {
  return (f.options || []).map(o => o.label)
}

function selectText(f) {
  const opts = f.options || []
  const hit = opts.find(o => String(o.value) === String(formData[f.field]))
  return hit ? hit.label : '请选择'
}

function selectIndex(f) {
  const opts = f.options || []
  const idx = opts.findIndex(o => String(o.value) === String(formData[f.field]))
  return idx >= 0 ? idx : 0
}

function onSelectChange(e) {
  const field = e && e.currentTarget && e.currentTarget.dataset && e.currentTarget.dataset.field
  if (!field) return
  const f = (formFields.value || []).find(x => String(x.field) === String(field))
  if (!f) return
  const opts = f.options || []
  const o = opts[e.detail.value]
  if (o) setFormField(field, o.value)
  if (field === 'leaveTypeId' && o) {
    const i = (leaveChildren.value || []).findIndex(lt => String(lt.leaveTypeId) === String(o.value))
    if (i >= 0) {
      activeLeaveIndex.value = i
      if (isLeave.value && !parentHasFields.value) {
        const child = leaveChildren.value[i]
        if (child && (child.formFields || []).length > 0) {
          formFields.value = normalizeFormFields(child.formFields)
          injectLeaveTypeOptions()
          loadDictFields()
          initFormData()
          setFormField('leaveTypeId', o.value)
        }
      }
    }
  }
}

function dtBaseYear() { return new Date().getFullYear() }

function dtColumns(f) {
  const by = dtBaseYear()
  const years = [by, by + 1].map(y => y + '年')
  const months = []
  for (let i = 1; i <= 12; i++) months.push(i + '月')
  const days = []
  for (let i = 1; i <= 31; i++) days.push(i + '日')
  const hours = []
  for (let i = 0; i < 24; i++) hours.push(pad(i) + '时')
  const mins = []
  for (let i = 0; i < 60; i += 5) mins.push(pad(i) + '分')
  if (f.type === 'date') return [years, months, days]
  if (f.type === 'time') return [hours, mins]
  return [years, months, days, hours, mins]
}

function dtIndexes(f) {
  const by = dtBaseYear()
  const type = f.type || 'datetime'
  const v = String(formData[f.field] || '')
  const now = new Date()
  const defY = now.getFullYear() - by
  const yi0 = defY >= 0 && defY <= 1 ? defY : 0
  const m = v.match(/(\d{4})-(\d{1,2})-(\d{1,2})/)
  const t = v.match(/(\d{1,2}):(\d{1,2})/)
  const yearIdx = m ? (parseInt(m[1], 10) - by >= 0 && parseInt(m[1], 10) - by <= 1 ? parseInt(m[1], 10) - by : 0) : yi0
  const monthIdx = m ? parseInt(m[2], 10) - 1 : now.getMonth()
  const dayIdx = m ? parseInt(m[3], 10) - 1 : now.getDate() - 1
  const hourIdx = t ? Math.min(23, parseInt(t[1], 10)) : (type === 'time' ? now.getHours() : 9)
  const minIdx = t ? Math.min(11, Math.floor(parseInt(t[2], 10) / 5)) : 0
  if (type === 'date') return [yearIdx, monthIdx, dayIdx]
  if (type === 'time') return [hourIdx, minIdx]
  return [yearIdx, monthIdx, dayIdx, hourIdx, minIdx]
}

function onDtChange(e) {
  const v = (e && e.detail && e.detail.value) || []
  const ds = (e && e.currentTarget && e.currentTarget.dataset) || {}
  const field = ds.field
  const type = ds.type || 'datetime'
  if (!field) return
  const by = dtBaseYear()
  const year = by + (v[0] || 0)
  const month = (v[1] !== undefined ? v[1] : 0) + 1
  const day = (v[2] !== undefined ? v[2] : 0) + 1
  const hour = v[3] !== undefined ? v[3] : 9
  const minute = (v[4] !== undefined ? v[4] : 0) * 5
  let val = ''
  if (type === 'date') {
    val = year + '-' + pad(month) + '-' + pad(day)
  } else if (type === 'time') {
    val = pad(hour) + ':' + pad(minute) + ':00'
  } else {
    val = year + '-' + pad(month) + '-' + pad(day) +
      ' ' + pad(hour) + ':' + pad(minute) + ':00'
  }
  setFormField(field, val)
}

function onSwitchTap(e) {
  const field = e && e.currentTarget && e.currentTarget.dataset && e.currentTarget.dataset.field
  if (!field) return
  const f = (formFields.value || []).find(x => String(x.field) === String(field))
  if (!f) return
  if (f.readonly === true) return
  setFormField(field, formData[field] ? 0 : 1)
}

function onFieldInput(e) {
  const field = e && e.currentTarget && e.currentTarget.dataset && e.currentTarget.dataset.field
  if (!field) return
  const f = (formFields.value || []).find(x => String(x.field) === String(field))
  if (f && f.readonly === true) return
  const val = (e && e.detail && e.detail.value !== undefined) ? e.detail.value : ''
  setFormField(field, val)
}

function isFileField(f) {
  if (!f) return false
  return f.type === 'image' || f.type === 'file'
}

function onChooseFile(e) {
  const field = e && e.currentTarget && e.currentTarget.dataset && e.currentTarget.dataset.field
  if (!field) return
  uni.chooseImage({
    count: 1,
    success: async (res) => {
      const path = res.tempFilePaths[0]
      const file = (res.tempFiles && res.tempFiles[0]) || {}
      const ext = getImageExtension(path, file)
      if (!isSupportedImageExtension(ext)) {
        uni.showToast({ title: '仅支持 jpg / png 格式', icon: 'none' })
        return
      }
      if (!ext && file.type) {
        const type = String(file.type).toLowerCase()
        if (type.indexOf('image') === 0 && (type.indexOf('jpg') === -1 && type.indexOf('jpeg') === -1 && type.indexOf('png') === -1)) {
          uni.showToast({ title: '仅支持 jpg / png 格式', icon: 'none' })
          return
        }
      }
      try {
        const image = await withLoading(
          () => imagePathToDataUri(path, ext),
          { title: '处理中...', mask: true }
        )
        setFormField(field, image.dataUri)
        uni.showToast({ title: '已选择附件', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: '图片处理失败，请重试', icon: 'none' })
      }
    }
  })
}

function onSubmit() {
  if (submitting.value || !typeInfo.value) return
  for (const f of formFields.value) {
    let val = formData[f.field]
    if (val === undefined || val === null || val === '') {
      const auto = identityDefaultValue(f)
      if (auto !== '') {
        val = auto
        setFormField(f.field, auto)
      }
    }
    if (f.required === true && (val === undefined || val === null || val === '')) {
      uni.showToast({ title: '请填写' + (f.label || f.field), icon: 'none' })
      return
    }
  }

  const info = typeInfo.value || {}
  const src = isLeave.value ? (activeLeaveType.value || info) : info
  const payload = {
    employeeId: employeeId.value,
    applicationType: info.applicationType,
    isUrgent: Number(formData.isUrgent) ? 1 : 0
  }
  if (src.flowCode) payload.flowCode = src.flowCode
  if (src.bindingId !== undefined && src.bindingId !== null && src.bindingId !== '') {
    payload.bindingId = src.bindingId
  }
  const leaveTypeId = (formData.leaveTypeId !== undefined && formData.leaveTypeId !== null && formData.leaveTypeId !== '')
    ? formData.leaveTypeId
    : (src.leaveTypeId !== undefined && src.leaveTypeId !== null ? src.leaveTypeId : '')
  if (leaveTypeId !== '') {
    payload.leaveTypeId = leaveTypeId
    payload.leaveTypeName = (src.leaveTypeName || src.categoryName || src.applicationTypeLabel || info.applicationTypeLabel || '')
  }
  formFields.value.forEach(f => {
    if (f.field === 'isUrgent') return
    let val = formData[f.field]
    if (val === undefined || val === null || val === '') {
      const auto = identityDefaultValue(f)
      if (auto !== '') {
        val = auto
        setFormField(f.field, auto)
      }
    }
    if (isFileField(f)) val = formData[f.field] || ''
    payload[FIELD_ALIAS[f.field] || f.field] = val
  })
  if (!payload.applyReason && payload.remark) payload.applyReason = payload.remark
  if (info.applicationType === 'supplement' && !payload.clockDatetime && payload.signTime) {
    payload.clockDatetime = payload.signTime
  }
  ;['remark', 'signTime', 'startTime', 'endTime', 'beginTime', 'stopTime', 'clockTime', 'leaveType', 'attachment'].forEach((k) => {
    if (Object.prototype.hasOwnProperty.call(payload, k)) delete payload[k]
  })

  submitting.value = true
  showLoading({ title: '提交中...' })
  submitApply(payload, { timeout: 60000 }).then(res => {
    hideLoading()
    if (res && res.code === 200) {
      uni.showToast({ title: pageTitle.value + '已提交', icon: 'success' })
      setTimeout(() => { uni.navigateBack({ delta: 1 }) }, 1000)
    } else {
      submitting.value = false
      uni.showToast({ title: (res && res.msg) || '提交失败', icon: 'none' })
    }
  }).catch(() => {
    hideLoading()
    submitting.value = false
  })
}
</script>

<style scoped>
.apply-page { min-height: 100vh; background: #F4F7FA; }

.apply-body { padding: 28rpx 28rpx 48rpx; }
.apply-loading { text-align: center; color: #B0B7C3; padding-top: 200rpx; font-size: 28rpx; }
.apply-section { background: #fff; border-radius: 24rpx; padding: 28rpx 24rpx; margin-bottom: 24rpx; box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.06); }
.apply-section-title { font-size: 28rpx; font-weight: 700; color: #1A1D28; margin-bottom: 20rpx; }
.apply-required { color: #FF5252; margin-left: 4rpx; }
.apply-row { display: flex; align-items: center; justify-content: space-between; min-height: 88rpx; }
.apply-row--picker:active { background: #F7F9FC; border-radius: 16rpx; }
/* uni-datetime-picker 在深色卡片内的样式适配 */
.apply-page :deep(.uni-datetime-picker) { width: 100%; }
.apply-page :deep(.uni-datetime-picker__input) { height: 88rpx; line-height: 88rpx; font-size: 28rpx; color: #1A1D28; }
.apply-value { font-size: 28rpx; color: #0B63CE; font-weight: 600; }
.apply-placeholder { font-size: 26rpx; color: #B0B7C3; }
.apply-arrow { font-size: 36rpx; color: #C4CBD6; margin-left: 8rpx; }
.apply-date-value { display: flex; align-items: center; min-width: 0; }
.apply-date-icon { margin-right: 12rpx; }
.apply-textarea { width: 100%; min-height: 200rpx; font-size: 28rpx; color: #1A1D28; line-height: 1.7; padding: 20rpx; background: #F7F9FC; border-radius: 16rpx; box-sizing: border-box; }
.apply-input { width: 100%; height: 88rpx; font-size: 28rpx; color: #1A1D28; padding: 0 20rpx; background: #F7F9FC; border-radius: 16rpx; box-sizing: border-box; }
.apply-switch-row { display: flex; align-items: center; }
/* 胶囊开关 */
.apply-switch-btn { width: 96rpx; height: 52rpx; border-radius: 26rpx; background: #E3E8EF; position: relative; transition: background 0.25s ease; flex-shrink: 0; }
.apply-switch-btn .apply-switch-knob { width: 44rpx; height: 44rpx; border-radius: 50%; background: #fff; position: absolute; top: 4rpx; left: 4rpx; box-shadow: 0 2rpx 6rpx rgba(17, 45, 78, 0.2); transition: transform 0.25s ease; }
.apply-switch-btn.on { background: linear-gradient(135deg, #0B63CE 0%, #4DA8E5 100%); }
.apply-switch-btn.on .apply-switch-knob { transform: translateX(44rpx); }
.apply-switch-label { font-size: 28rpx; color: #9AA3AF; margin-left: 20rpx; font-weight: 500; }
.apply-switch-label-on { color: #0B63CE; font-weight: 700; }
.apply-file-row { display: flex; align-items: center; }
.apply-file-btn { font-size: 26rpx; color: #0B63CE; background: rgba(11, 99, 206, 0.08); padding: 14rpx 28rpx; border-radius: 999rpx; margin-right: 16rpx; font-weight: 600; }
.apply-file-btn:active { opacity: 0.75; }
.apply-file-name { font-size: 24rpx; color: #9AA3AF; flex: 1; }
.apply-file-name.is-on { color: #0B63CE; font-weight: 600; }
.apply-file-tip { display: block; font-size: 22rpx; color: #B0B7C3; margin: 12rpx 0 8rpx; }
.apply-file-desc { width: 100%; height: 80rpx; font-size: 26rpx; color: #1A1D28; padding: 0 20rpx; background: #F7F9FC; border-radius: 16rpx; box-sizing: border-box; margin-top: 8rpx; }
.apply-submit { width: 100%; height: 96rpx; background: linear-gradient(135deg, #0B63CE 0%, #4DA8E5 100%); border-radius: 48rpx; display: flex; align-items: center; justify-content: center; box-shadow: 0 8rpx 28rpx rgba(11, 99, 206, 0.24); margin-top: 48rpx; }
.apply-submit:active { transform: scale(0.99); opacity: 0.9; }
.apply-submit-text { font-size: 34rpx; font-weight: 700; color: #fff; letter-spacing: 6rpx; }

/* Light surface and readable secondary information. */
.apply-section { border: 1rpx solid #e5ebf2; border-radius: 16rpx; box-shadow: none; } .apply-placeholder { color: #657287; }
</style>

<style scoped>
.apply-body { box-sizing: border-box; width: 100%; max-width: 720px; margin: 0 auto; }
.apply-retry { margin: 24rpx auto; padding: 20rpx; color: #0b63ce; }
@media (min-width: 600px) {
  .apply-body { padding: 14px 14px 24px; }
  .apply-loading { padding-top: 100px; font-size: 14px; }
  .apply-retry { margin: 12px auto; padding: 10px; }
  .apply-section { padding: 14px 12px; margin-bottom: 12px; border-radius: 8px; }
  .apply-section-title { font-size: 14px; margin-bottom: 10px; }
  .apply-row { min-height: 44px; }
  .apply-value, .apply-input, .apply-textarea, .apply-switch-label { font-size: 14px; }
  .apply-date-icon { width: 16px !important; height: 16px !important; margin-right: 6px; }
  .apply-placeholder, .apply-file-btn, .apply-file-desc { font-size: 13px; }
  .apply-input { height: 44px; padding: 0 10px; border-radius: 8px; }
  .apply-textarea { min-height: 100px; padding: 10px; border-radius: 8px; }
  .apply-arrow { font-size: 18px; margin-left: 4px; }
  .apply-switch-btn { width: 48px; height: 26px; border-radius: 13px; }
  .apply-switch-btn .apply-switch-knob { width: 22px; height: 22px; top: 2px; left: 2px; }
  .apply-switch-btn.on .apply-switch-knob { transform: translateX(22px); }
  .apply-switch-label { margin-left: 10px; }
  .apply-file-btn { padding: 7px 14px; margin-right: 8px; }
  .apply-file-name { font-size: 12px; }
  .apply-file-tip { font-size: 11px; margin: 6px 0 4px; }
  .apply-file-desc { height: 40px; padding: 0 10px; margin-top: 4px; border-radius: 8px; }
  .apply-submit { height: 48px; border-radius: 24px; margin-top: 24px; }
  .apply-submit-text { font-size: 17px; letter-spacing: 3px; }
}
</style>
