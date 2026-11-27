<template>
  <view class="cosco-vform">
    <app-nav-bar theme="white" :title="isEdit ? '编辑同行人' : '添加同行人'" />

    <!-- 表单卡片：字段名与输入框同一行 -->
    <view class="cosco-vform-card">
      <!-- 访客姓名 * -->
      <view class="cosco-vform-field">
        <view class="cosco-vform-field-header">
          <text class="cosco-vform-label">访客姓名</text>
          <text class="cosco-vform-required">*</text>
        </view>
        <view class="cosco-vform-input-wrap">
          <input class="cosco-vform-input" type="text" placeholder="请输入访客姓名" placeholder-class="cosco-vform-placeholder" v-model="visitorName" />
        </view>
      </view>

      <!-- 访客类型 -->
      <view class="cosco-vform-field">
        <view class="cosco-vform-field-header">
          <text class="cosco-vform-label">访客类型</text>
        </view>
        <picker class="cosco-vform-picker" mode="selector" :range="visitorTypeLabels" :value="visitorTypeIndex" @change="onVisitorTypeChange">
          <view class="cosco-vform-input-wrap cosco-vform-input-wrap--picker">
            <text :class="visitorType ? 'cosco-vform-value' : 'cosco-vform-value-empty'">{{ visitorTypeLabel(visitorType) }}</text>
            <app-svg class="cosco-vform-arrow" name="chevron-right" size="28rpx" tone="muted" />
          </view>
        </picker>
      </view>

      <!-- 手机号 -->
      <view class="cosco-vform-field">
        <view class="cosco-vform-field-header">
          <text class="cosco-vform-label">访客手机号</text>
        </view>
        <view class="cosco-vform-input-wrap">
          <input class="cosco-vform-input" type="number" maxlength="11" placeholder="选填" placeholder-class="cosco-vform-placeholder" v-model="phone" />
        </view>
      </view>

      <!-- 企业名称 -->
      <view class="cosco-vform-field">
        <view class="cosco-vform-field-header">
          <text class="cosco-vform-label">企业名称</text>
        </view>
        <view class="cosco-vform-input-wrap">
          <input class="cosco-vform-input" type="text" placeholder="选填" placeholder-class="cosco-vform-placeholder" v-model="companyName" />
        </view>
      </view>

      <!-- 证件类型 -->
      <view class="cosco-vform-field">
        <view class="cosco-vform-field-header">
          <text class="cosco-vform-label">证件类型</text>
          <text class="cosco-vform-required">*</text>
        </view>
        <picker class="cosco-vform-picker" mode="selector" :range="idTypeLabels" :value="idTypeIndex" @change="onIdTypeChange">
          <view class="cosco-vform-input-wrap cosco-vform-input-wrap--picker">
            <text :class="idType ? 'cosco-vform-value' : 'cosco-vform-value-empty'">{{ idTypeLabel(idType) }}</text>
            <app-svg class="cosco-vform-arrow" name="chevron-right" size="28rpx" tone="muted" />
          </view>
        </picker>
      </view>

      <!-- 证件号码 -->
      <view class="cosco-vform-field">
        <view class="cosco-vform-field-header">
          <text class="cosco-vform-label">证件号码</text>
          <text class="cosco-vform-required">*</text>
        </view>
        <view class="cosco-vform-input-wrap">
          <input class="cosco-vform-input" type="text" placeholder="请输入证件号码" placeholder-class="cosco-vform-placeholder" v-model="idNo" />
        </view>
      </view>

      <!-- 车牌号 -->
      <view class="cosco-vform-field">
        <view class="cosco-vform-field-header">
          <text class="cosco-vform-label">车牌号</text>
        </view>
        <view class="cosco-vform-input-wrap">
          <input class="cosco-vform-input" type="text" maxlength="8" placeholder="选填" placeholder-class="cosco-vform-placeholder" v-model="carNo" />
        </view>
      </view>

      <!-- 照片为选填，接口仅接受已上传地址 -->
      <view class="cosco-vform-field cosco-vform-field--stack">
        <view class="cosco-vform-field-header">
          <text class="cosco-vform-label">访客照片（选填）</text>
        </view>
        <app-visitor-photo v-model="photoUrl" />
        <text class="cosco-vform-photo-note">照片上传暂不可用，提交预约前请移除本地照片</text>
      </view>
    </view>

    <!-- 保存按钮 -->
    <view class="cosco-vform-submit" role="button" :aria-disabled="saving" hover-class="cosco-vform-submit--active" :hover-stay-time="80" @tap="onSave">
      <text class="cosco-vform-submit-text">{{ saving ? '保存中…' : '保存' }}</text>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { VISITOR_TYPES, ID_TYPES, visitorTypeLabel, idTypeLabel } from '@/utils/visitor'

const COMPANION_KEY = 'visitor_companions'

const isEdit = ref(false)
const saving = ref(false)
const editIndex = ref(-1)
const visitorTypeLabels = VISITOR_TYPES.map((i) => i.label)
const idTypeLabels = ID_TYPES.map((i) => i.label)
const visitorTypeIndex = ref(0)
const idTypeIndex = ref(0)
const visitorName = ref('')
const visitorType = ref('1')
const phone = ref('')
const companyName = ref('')
const idType = ref('ID_CARD_2')
const idNo = ref('')
const carNo = ref('')
const photoUrl = ref('')

onLoad((options) => {
  if (options && options.index !== undefined && options.index !== '') {
    isEdit.value = true
    editIndex.value = parseInt(options.index, 10)
    const list = uni.getStorageSync(COMPANION_KEY) || []
    const item = list[editIndex.value]
    if (item) {
      visitorName.value = item.visitorName || ''
      phone.value = item.phone || ''
      companyName.value = item.companyName || ''
      idNo.value = item.idNo || ''
      carNo.value = item.carNo || ''
      photoUrl.value = item.photoUrl || ''
      const vIdx = VISITOR_TYPES.findIndex((i) => i.value === String(item.visitorType))
      visitorTypeIndex.value = vIdx >= 0 ? vIdx : 0
      visitorType.value = VISITOR_TYPES[visitorTypeIndex.value].value
      const iTIdx = ID_TYPES.findIndex((i) => i.value === String(item.idType))
      idTypeIndex.value = iTIdx >= 0 ? iTIdx : 0
      idType.value = ID_TYPES[idTypeIndex.value].value
    }
  }
})

function onVisitorTypeChange(e) {
  visitorTypeIndex.value = Number(e.detail.value)
  visitorType.value = VISITOR_TYPES[visitorTypeIndex.value].value
}

function onIdTypeChange(e) {
  idTypeIndex.value = Number(e.detail.value)
  idType.value = ID_TYPES[idTypeIndex.value].value
}

function isValidPhone(p) {
  return !p || /^1[3-9]\d{9}$/.test(p)
}

function onSave() {
  if (saving.value) return
  if (!visitorName.value.trim()) { uni.showToast({ title: '请输入访客姓名', icon: 'none' }); return }
  if (!idNo.value.trim()) { uni.showToast({ title: '请选择证件类型并填写证件号码', icon: 'none' }); return }
  if (!isValidPhone(phone.value)) { uni.showToast({ title: '手机号格式不正确', icon: 'none' }); return }

  const list = uni.getStorageSync(COMPANION_KEY) || []
  if (!Array.isArray(list) || (isEdit.value && (!Number.isInteger(editIndex.value) || editIndex.value < 0 || editIndex.value >= list.length))) {
    uni.showToast({ title: '同行人信息已变化，请返回重新选择', icon: 'none' })
    return
  }
  const form = {
    visitorName: visitorName.value.trim(),
    visitorType: visitorType.value,
    phone: phone.value,
    companyName: companyName.value.trim(),
    idType: idType.value,
    idNo: idNo.value.trim(),
    carNo: carNo.value.trim(),
    photoUrl: photoUrl.value
  }
  if (isEdit.value && editIndex.value >= 0) {
    list[editIndex.value] = form
  } else {
    list.push(form)
  }
  try {
    uni.setStorageSync(COMPANION_KEY, list)
  } catch (error) {
    uni.showToast({ title: '保存失败，请重试', icon: 'none' })
    return
  }
  saving.value = true
  uni.showToast({ title: '已保存', icon: 'success' })
  setTimeout(() => { uni.navigateBack({ delta: 1 }) }, 600)
}
</script>

<style scoped>
.cosco-vform {
  min-height: 100vh;
  padding-bottom: calc(40rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
  background: #F4F7FA;
}

/* ========== 表单卡片 ========== */
.cosco-vform-card {
  box-sizing: border-box;
  max-width: 680px;
  margin: 24rpx auto 0;
  border-radius: 24rpx;
  background: #FFFFFF;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(17, 45, 78, 0.05);
}

/* 每行：左字段名 + 右输入/取值，与访客预约页保持一致 */
.cosco-vform-field {
  display: flex;
  align-items: center;
  box-sizing: border-box;
  min-height: 104rpx;
  padding: 0 28rpx;
}

.cosco-vform-field + .cosco-vform-field {
  border-top: 1rpx solid #F1F4F8;
}

/* 照片等需要竖排的字段 */
.cosco-vform-field--stack {
  flex-direction: column;
  align-items: stretch;
  padding: 26rpx 28rpx;
  gap: 16rpx;
}

.cosco-vform-field--stack .cosco-vform-field-header {
  margin-bottom: 0;
}

.cosco-vform-field-header {
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.cosco-vform-label {
  font-size: 28rpx;
  font-weight: 400;
  line-height: 1.4;
  color: #1A1D28;
}

.cosco-vform-required {
  margin-left: 4rpx;
  color: #E64340;
  font-size: 28rpx;
  line-height: 1.4;
}

.cosco-vform-input-wrap {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex: 1;
  min-width: 0;
  margin-left: 20rpx;
}

.cosco-vform-input-wrap--picker {
  gap: 8rpx;
}

.cosco-vform-input {
  flex: 1;
  min-width: 0;
  height: 60rpx;
  font-size: 28rpx;
  color: #1A1D28;
  text-align: right;
}

.cosco-vform-placeholder {
  color: #9AA7B8;
  font-size: 28rpx;
}

.cosco-vform-value {
  font-size: 28rpx;
  color: #1A1D28;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.cosco-vform-value-empty {
  font-size: 28rpx;
  color: #9AA7B8;
}

.cosco-vform-arrow {
  flex-shrink: 0;
  margin-left: 4rpx;
}

.cosco-vform-picker {
  flex: 1;
  min-width: 0;
}

.cosco-vform-photo-note {
  display: block;
  color: #9AA7B8;
  font-size: 24rpx;
  line-height: 1.5;
}

/* ========== 保存按钮 ========== */
.cosco-vform-submit {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  margin: 40rpx 24rpx 0;
  border-radius: 20rpx;
  background: #0B63CE;
  box-shadow: 0 8rpx 20rpx rgba(11, 99, 206, 0.18);
  transition: background-color 0.2s ease, transform 0.2s ease;
}

/* 小程序端由 hover-class 触发，H5 端由 :active 触发 */
.cosco-vform-submit--active,
.cosco-vform-submit:active {
  background: #0A57B7;
  transform: scale(0.995);
}

.cosco-vform-submit-text {
  color: #FFFFFF;
  font-size: 32rpx;
  font-weight: 700;
  letter-spacing: 0;
}

/* ========== 宽屏适配 ========== */
@media (min-width: 600px) {
  .cosco-vform-card {
    margin-top: 14px;
    border-radius: 12px;
  }
  .cosco-vform-field {
    min-height: 54px;
    padding: 0 16px;
  }
  .cosco-vform-field--stack {
    padding: 14px 16px;
    gap: 8px;
  }
  .cosco-vform-label,
  .cosco-vform-required {
    font-size: 15px;
  }
  .cosco-vform-input,
  .cosco-vform-value {
    font-size: 15px;
  }
  .cosco-vform-input {
    height: 32px;
  }
  .cosco-vform-placeholder,
  .cosco-vform-value-empty {
    font-size: 14px;
  }
  .cosco-vform-input-wrap {
    margin-left: 12px;
  }
  .cosco-vform-arrow {
    width: 15px !important;
    height: 15px !important;
    margin-left: 2px;
  }
  .cosco-vform-photo-note {
    font-size: 12px;
  }
  .cosco-vform-submit {
    height: 48px;
    margin: 22px 24px 0;
    border-radius: 10px;
  }
  .cosco-vform-submit-text {
    font-size: 16px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .cosco-vform-submit {
    transition: none;
  }
}
</style>
