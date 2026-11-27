<template>
  <view class="visitor-photo">
    <view v-if="modelValue" class="visitor-photo__preview" :style="sizeStyle">
      <image
        class="visitor-photo__image"
        :src="modelValue"
        mode="aspectFill"
        @tap="preview"
      />
      <view v-if="!disabled" class="visitor-photo__remove" @tap.stop="remove">
        <app-svg name="close" size="24rpx" tone="white" />
      </view>
    </view>
    <view
      v-else
      class="visitor-photo__add"
      :class="{ 'visitor-photo__add--disabled': disabled }"
      :style="sizeStyle"
      @tap="choose"
    >
      <app-svg name="camera" size="40rpx" tone="muted" />
      <text class="visitor-photo__hint">{{ hint }}</text>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { withLoading } from '@/composables/use-loading'
import {
  getImageExtension,
  imagePathToDataUri,
  isSupportedImageExtension
} from '@/utils/image-base64'

const props = defineProps({
  modelValue: { type: String, default: '' },
  disabled: { type: Boolean, default: false },
  hint: { type: String, default: '拍照 / 相册' },
  size: { type: String, default: '200rpx' }
})

const emit = defineEmits(['update:modelValue', 'change'])
const sizeStyle = computed(() => ({ width: props.size, height: props.size }))

function chooseImage() {
  return new Promise((resolve, reject) => {
    uni.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      success: resolve,
      fail: reject
    })
  })
}

async function choose() {
  if (props.disabled) return
  try {
    const result = await chooseImage()
    const filePath = result.tempFilePaths[0]
    const file = (result.tempFiles && result.tempFiles[0]) || {}
    const extension = getImageExtension(filePath, file)
    if (!isSupportedImageExtension(extension)) {
      uni.showToast({ title: '仅支持 jpg / png 格式', icon: 'none' })
      return
    }
    const image = await withLoading(
      () => imagePathToDataUri(filePath, extension),
      { title: '处理中...', mask: true }
    )
    emit('update:modelValue', image.dataUri)
    emit('change', image)
    uni.showToast({ title: '已选择照片', icon: 'success' })
  } catch (error) {
    if (String(error?.errMsg || error).toLowerCase().includes('cancel')) return
    uni.showToast({ title: '照片处理失败，请重试', icon: 'none' })
  }
}

function remove() {
  emit('update:modelValue', '')
  emit('change', { dataUri: '', sizeKb: 0 })
}

function preview() {
  if (!props.modelValue) return
  uni.previewImage({ urls: [props.modelValue], current: props.modelValue })
}
</script>

<style scoped>
.visitor-photo {
  display: flex;
  align-items: center;
}

.visitor-photo__add {
  border: 2rpx dashed #C6D4E6;
  border-radius: 20rpx;
  background: #F8FAFD;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}

.visitor-photo__add:active {
  background: #EEF4FC;
}

.visitor-photo__add--disabled {
  opacity: 0.6;
}

.visitor-photo__hint {
  margin-top: 12rpx;
  color: #8A94A6;
  font-size: 24rpx;
}

.visitor-photo__preview {
  position: relative;
}

.visitor-photo__image {
  width: 100%;
  height: 100%;
  border-radius: 20rpx;
  background: #F0F3F8;
}

.visitor-photo__remove {
  position: absolute;
  right: -14rpx;
  top: -14rpx;
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.55);
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
