<template>
	<view class="container">
		<app-nav-bar theme="white" title="修改头像" />

		<view class="page-body uni-content-info">
			<view class='cropper-content'>
				<view v-if="isShowImg" class="uni-corpper" :style="'width:'+cropperInitW+'px;height:'+cropperInitH+'px;background:#000'">
					<view class="uni-corpper-content" :style="'width:'+cropperW+'px;height:'+cropperH+'px;left:'+cropperL+'px;top:'+cropperT+'px'">
						<image :src="imageSrc" :style="'width:'+cropperW+'px;height:'+cropperH+'px'"></image>
						<view class="uni-corpper-crop-box" @touchstart.stop="contentStartMove" @touchmove.stop="contentMoveing" @touchend.stop="contentTouchEnd"
						    :style="'left:'+cutL+'px;top:'+cutT+'px;right:'+cutR+'px;bottom:'+cutB+'px'">
							<view class="uni-cropper-view-box">
								<view class="uni-cropper-dashed-h"></view>
								<view class="uni-cropper-dashed-v"></view>
								<view class="uni-cropper-line-t" data-drag="top" @touchstart.stop="dragStart" @touchmove.stop="dragMove"></view>
								<view class="uni-cropper-line-r" data-drag="right" @touchstart.stop="dragStart" @touchmove.stop="dragMove"></view>
								<view class="uni-cropper-line-b" data-drag="bottom" @touchstart.stop="dragStart" @touchmove.stop="dragMove"></view>
								<view class="uni-cropper-line-l" data-drag="left" @touchstart.stop="dragStart" @touchmove.stop="dragMove"></view>
								<view class="uni-cropper-point point-t" data-drag="top" @touchstart.stop="dragStart" @touchmove.stop="dragMove"></view>
								<view class="uni-cropper-point point-tr" data-drag="topTight"></view>
								<view class="uni-cropper-point point-r" data-drag="right" @touchstart.stop="dragStart" @touchmove.stop="dragMove"></view>
								<view class="uni-cropper-point point-rb" data-drag="rightBottom" @touchstart.stop="dragStart" @touchmove.stop="dragMove"></view>
								<view class="uni-cropper-point point-b" data-drag="bottom" @touchstart.stop="dragStart" @touchmove.stop="dragMove"></view>
								<view class="uni-cropper-point point-bl" data-drag="bottomLeft"></view>
								<view class="uni-cropper-point point-l" data-drag="left" @touchstart.stop="dragStart" @touchmove.stop="dragMove"></view>
								<view class="uni-cropper-point point-lt" data-drag="leftTop"></view>
							</view>
						</view>
					</view>
				</view>
			</view>
			<view class='cropper-config'>
				<button type="primary reverse" @click="getImage" style='margin-top: 30rpx;'> 选择头像 </button>
				<button class="avatar-submit" type="warn" @click="getImageInfo" style='margin-top: 30rpx;'> 提交 </button>
			</view>
			<canvas canvas-id="myCanvas" :style="'position:absolute;border: 1px solid red; width:'+imageW+'px;height:'+imageH+'px;top:-9999px;left:-9999px;'"></canvas>
		</view>
	</view>
</template>

<script setup>
import { ref } from 'vue'
import { onReady } from '@dcloudio/uni-app'
import config from '@/config'
import { uploadAvatar } from '@/api/auth'
import { avatarGeometry } from '@/utils/avatar-geometry'
import { useUserStore } from '@/stores/user'
import { hideLoading, showLoading } from '@/composables/use-loading'

const baseUrl = config.baseUrl
const user = useUserStore()

const sysInfo = uni.getSystemInfoSync()
const SCREEN_WIDTH = sysInfo.windowWidth || sysInfo.screenWidth
let PAGE_X
let PAGE_Y
let T_PAGE_X
let T_PAGE_Y
let CUT_L
let CUT_T
let CUT_R
let CUT_B
let IMG_RATIO
let IMG_REAL_W
let IMG_REAL_H
let DRAFG_MOVE_RATIO = 1
const DRAW_IMAGE_W = SCREEN_WIDTH

const imageSrc = ref(user.avatar || '')
const isShowImg = ref(false)
const cropperInitW = ref(SCREEN_WIDTH)
const cropperInitH = ref(SCREEN_WIDTH)
const cropperW = ref(SCREEN_WIDTH)
const cropperH = ref(SCREEN_WIDTH)
const cropperL = ref(0)
const cropperT = ref(0)
const scaleP = ref(0)
const imageW = ref(0)
const imageH = ref(0)
const cutL = ref(0)
const cutT = ref(0)
const cutB = ref(SCREEN_WIDTH)
const cutR = ref('100%')
const qualityWidth = ref(DRAW_IMAGE_W)
const innerAspectRadio = ref(DRAFG_MOVE_RATIO)

onReady(() => {
	loadImage()
})

function setData(obj) {
	Object.keys(obj).forEach((key) => {
		const map = {
			imageSrc, isShowImg, cropperInitW, cropperInitH, cropperW, cropperH,
			cropperL, cropperT, scaleP, imageW, imageH, cutL, cutT, cutB, cutR,
			qualityWidth, innerAspectRadio
		}
		if (map[key]) map[key].value = obj[key]
	})
}

function getImage() {
	uni.chooseImage({
		success: (res) => {
			setData({ imageSrc: res.tempFilePaths[0] })
			loadImage()
		}
	})
}

function loadImage() {
  isShowImg.value = false
  if (!imageSrc.value) return
  uni.getImageInfo({
    src: imageSrc.value,
    success: (info) => {
      const geometry = avatarGeometry(info.width, info.height, SCREEN_WIDTH)
      if (!geometry) {
        uni.showToast({ title: '图片尺寸无效', icon: 'none' })
        return
      }
      IMG_RATIO = info.width / info.height
      IMG_REAL_W = geometry.width
      IMG_REAL_H = geometry.height
      setData({
        cropperW: geometry.width,
        cropperH: geometry.height,
        cropperL: (SCREEN_WIDTH - geometry.width) / 2,
        cropperT: (SCREEN_WIDTH - geometry.height) / 2,
        cutL: geometry.left,
        cutT: geometry.top,
        cutR: geometry.right,
        cutB: geometry.bottom,
        imageW: geometry.width,
        imageH: geometry.height,
        scaleP: geometry.width / SCREEN_WIDTH,
        qualityWidth: DRAW_IMAGE_W,
        innerAspectRadio: IMG_RATIO,
        isShowImg: true
      })
    },
    fail: () => uni.showToast({ title: '图片读取失败，请重新选择', icon: 'none' })
  })
}

function contentStartMove(e) {
	PAGE_X = e.touches[0].pageX
	PAGE_Y = e.touches[0].pageY
}

function contentMoveing(e) {
	var dragLengthX = (PAGE_X - e.touches[0].pageX) * DRAFG_MOVE_RATIO
	var dragLengthY = (PAGE_Y - e.touches[0].pageY) * DRAFG_MOVE_RATIO
	if (dragLengthX > 0) {
		if (cutL.value - dragLengthX < 0) dragLengthX = cutL.value
	} else {
		if (cutR.value + dragLengthX < 0) dragLengthX = -cutR.value
	}

	if (dragLengthY > 0) {
		if (cutT.value - dragLengthY < 0) dragLengthY = cutT.value
	} else {
		if (cutB.value + dragLengthY < 0) dragLengthY = -cutB.value
	}
	setData({
		cutL: cutL.value - dragLengthX,
		cutT: cutT.value - dragLengthY,
		cutR: cutR.value + dragLengthX,
		cutB: cutB.value + dragLengthY
	})

	PAGE_X = e.touches[0].pageX
	PAGE_Y = e.touches[0].pageY
}

function contentTouchEnd() {}

function getImageInfo() {
	if (!isShowImg.value || !imageSrc.value || !IMG_REAL_W || !IMG_REAL_H) {
		uni.showToast({ title: '请先选择有效图片', icon: 'none' })
		return
	}
	showLoading({ title: '图片生成中...' })
	const ctx = uni.createCanvasContext('myCanvas')
	ctx.drawImage(imageSrc.value, 0, 0, IMG_REAL_W, IMG_REAL_H)
	ctx.draw(true, () => {
		var canvasW = ((cropperW.value - cutL.value - cutR.value) / cropperW.value) * IMG_REAL_W
		var canvasH = ((cropperH.value - cutT.value - cutB.value) / cropperH.value) * IMG_REAL_H
		var canvasL = (cutL.value / cropperW.value) * IMG_REAL_W
		var canvasT = (cutT.value / cropperH.value) * IMG_REAL_H
		uni.canvasToTempFilePath({
			x: canvasL,
			y: canvasT,
			width: canvasW,
			height: canvasH,
			destWidth: canvasW,
			destHeight: canvasH,
			quality: 0.5,
			canvasId: 'myCanvas',
			success: (res) => {
				uploadAvatar({ name: 'avatarfile', filePath: res.tempFilePath }).then(response => {
					if (!response.path) throw new Error('上传结果未返回头像地址')
					user.setAvatar(response.fullUrl || (baseUrl + response.path))
					uni.showToast({ title: '修改成功', icon: 'success' })
					uni.navigateBack()
				}).catch((e) => {
					uni.showToast({ title: (e && (e.msg || e.message)) || '上传失败', icon: 'none' })
				})
			},
			fail: () => {
				uni.showToast({ title: '头像生成失败，请重试', icon: 'none' })
			},
			complete: () => hideLoading()
		})
	})
}

function dragStart(e) {
	T_PAGE_X = e.touches[0].pageX
	T_PAGE_Y = e.touches[0].pageY
	CUT_L = cutL.value
	CUT_R = cutR.value
	CUT_B = cutB.value
	CUT_T = cutT.value
}

function dragMove(e) {
	var dragType = e.target.dataset.drag
	switch (dragType) {
		case 'right': {
			var dragLength = (T_PAGE_X - e.touches[0].pageX) * DRAFG_MOVE_RATIO
			if (CUT_R + dragLength < 0) dragLength = -CUT_R
			setData({ cutR: CUT_R + dragLength })
			break
		}
		case 'left': {
			var dragLengthL = (T_PAGE_X - e.touches[0].pageX) * DRAFG_MOVE_RATIO
			if (CUT_L - dragLengthL < 0) dragLengthL = CUT_L
			if ((CUT_L - dragLengthL) > (cropperW.value - cutR.value)) dragLengthL = CUT_L - (cropperW.value - cutR.value)
			setData({ cutL: CUT_L - dragLengthL })
			break
		}
		case 'top': {
			var dragLengthT = (T_PAGE_Y - e.touches[0].pageY) * DRAFG_MOVE_RATIO
			if (CUT_T - dragLengthT < 0) dragLengthT = CUT_T
			if ((CUT_T - dragLengthT) > (cropperH.value - cutB.value)) dragLengthT = CUT_T - (cropperH.value - cutB.value)
			setData({ cutT: CUT_T - dragLengthT })
			break
		}
		case 'bottom': {
			var dragLengthB = (T_PAGE_Y - e.touches[0].pageY) * DRAFG_MOVE_RATIO
			if (CUT_B + dragLengthB < 0) dragLengthB = -CUT_B
			setData({ cutB: CUT_B + dragLengthB })
			break
		}
		case 'rightBottom': {
			var dragLengthX = (T_PAGE_X - e.touches[0].pageX) * DRAFG_MOVE_RATIO
			var dragLengthY = (T_PAGE_Y - e.touches[0].pageY) * DRAFG_MOVE_RATIO
			if (CUT_B + dragLengthY < 0) dragLengthY = -CUT_B
			if (CUT_R + dragLengthX < 0) dragLengthX = -CUT_R
			setData({
				cutB: CUT_B + dragLengthY,
				cutR: CUT_R + dragLengthX
			})
			break
		}
		default:
			break
	}
}
</script>

<style scoped>
	.avatar-submit:not([disabled]) { background-color: #005cc9; }
	.cropper-config {
		padding: 20rpx 40rpx;
	}

	.cropper-content {
		min-height: 750rpx;
		width: 100%;
	}

	.uni-corpper {
		position: relative;
		overflow: hidden;
		-webkit-user-select: none;
		-moz-user-select: none;
		-ms-user-select: none;
		user-select: none;
		-webkit-tap-highlight-color: transparent;
		-webkit-touch-callout: none;
		box-sizing: border-box;
	}

	.uni-corpper-content {
		position: relative;
	}

	.uni-corpper-content image {
		display: block;
		width: 100%;
		min-width: 0 !important;
		max-width: none !important;
		height: 100%;
		min-height: 0 !important;
		max-height: none !important;
		image-orientation: 0deg !important;
		margin: 0 auto;
	}

	/* 移动图片效果 */
	.uni-cropper-drag-box {
		position: absolute;
		top: 0;
		right: 0;
		bottom: 0;
		left: 0;
		cursor: move;
		background: rgba(0, 0, 0, 0.6);
		z-index: 1;
	}

	/* 内部的信息 */
	.uni-corpper-crop-box {
		position: absolute;
		background: rgba(255, 255, 255, 0.3);
		z-index: 2;
	}

	.uni-corpper-crop-box .uni-cropper-view-box {
		position: relative;
		display: block;
		width: 100%;
		height: 100%;
		overflow: visible;
		outline: 1rpx solid #0B63CE;
		outline-color: rgba(11, 99, 206, .75)
	}

	/* 横向虚线 */
	.uni-cropper-dashed-h {
		position: absolute;
		top: 33.33333333%;
		left: 0;
		width: 100%;
		height: 33.33333333%;
		border-top: 1rpx dashed rgba(255, 255, 255, 0.5);
		border-bottom: 1rpx dashed rgba(255, 255, 255, 0.5);
	}

	/* 纵向虚线 */
	.uni-cropper-dashed-v {
		position: absolute;
		left: 33.33333333%;
		top: 0;
		width: 33.33333333%;
		height: 100%;
		border-left: 1rpx dashed rgba(255, 255, 255, 0.5);
		border-right: 1rpx dashed rgba(255, 255, 255, 0.5);
	}

	/* 四个方向的线  为了之后的拖动事件*/
	.uni-cropper-line-t {
		position: absolute;
		display: block;
		width: 100%;
		background-color: #0B63CE;
		top: 0;
		left: 0;
		height: 1rpx;
		opacity: 0.1;
		cursor: n-resize;
	}

	.uni-cropper-line-t::before {
		content: '';
		position: absolute;
		top: 50%;
		right: 0rpx;
		width: 100%;
		-webkit-transform: translate3d(0, -50%, 0);
		transform: translate3d(0, -50%, 0);
		bottom: 0;
		height: 41rpx;
		background: transparent;
		z-index: 11;
	}

	.uni-cropper-line-r {
		position: absolute;
		display: block;
		background-color: #0B63CE;
		top: 0;
		right: 0rpx;
		width: 1rpx;
		opacity: 0.1;
		height: 100%;
		cursor: e-resize;
	}

	.uni-cropper-line-r::before {
		content: '';
		position: absolute;
		top: 0;
		left: 50%;
		width: 41rpx;
		-webkit-transform: translate3d(-50%, 0, 0);
		transform: translate3d(-50%, 0, 0);
		bottom: 0;
		height: 100%;
		background: transparent;
		z-index: 11;
	}

	.uni-cropper-line-b {
		position: absolute;
		display: block;
		width: 100%;
		background-color: #0B63CE;
		bottom: 0;
		left: 0;
		height: 1rpx;
		opacity: 0.1;
		cursor: s-resize;
	}

	.uni-cropper-line-b::before {
		content: '';
		position: absolute;
		top: 50%;
		right: 0rpx;
		width: 100%;
		-webkit-transform: translate3d(0, -50%, 0);
		transform: translate3d(0, -50%, 0);
		bottom: 0;
		height: 41rpx;
		background: transparent;
		z-index: 11;
	}

	.uni-cropper-line-l {
		position: absolute;
		display: block;
		background-color: #0B63CE;
		top: 0;
		left: 0;
		width: 1rpx;
		opacity: 0.1;
		height: 100%;
		cursor: w-resize;
	}

	.uni-cropper-line-l::before {
		content: '';
		position: absolute;
		top: 0;
		left: 50%;
		width: 41rpx;
		-webkit-transform: translate3d(-50%, 0, 0);
		transform: translate3d(-50%, 0, 0);
		bottom: 0;
		height: 100%;
		background: transparent;
		z-index: 11;
	}

	.uni-cropper-point {
		width: 5rpx;
		height: 5rpx;
		background-color: #0B63CE;
		opacity: .75;
		position: absolute;
		z-index: 3;
	}

	.point-t {
		top: -3rpx;
		left: 50%;
		margin-left: -3rpx;
		cursor: n-resize;
	}

	.point-tr {
		top: -3rpx;
		left: 100%;
		margin-left: -3rpx;
		cursor: n-resize;
	}

	.point-r {
		top: 50%;
		left: 100%;
		margin-left: -3rpx;
		margin-top: -3rpx;
		cursor: n-resize;
	}

	.point-rb {
		left: 100%;
		top: 100%;
		-webkit-transform: translate3d(-50%, -50%, 0);
		transform: translate3d(-50%, -50%, 0);
		cursor: n-resize;
		width: 36rpx;
		height: 36rpx;
		background-color: #0B63CE;
		position: absolute;
		z-index: 1112;
		opacity: 1;
	}

	.point-b {
		left: 50%;
		top: 100%;
		margin-left: -3rpx;
		margin-top: -3rpx;
		cursor: n-resize;
	}

	.point-bl {
		left: 0%;
		top: 100%;
		margin-left: -3rpx;
		margin-top: -3rpx;
		cursor: n-resize;
	}

	.point-l {
		left: 0%;
		top: 50%;
		margin-left: -3rpx;
		margin-top: -3rpx;
		cursor: n-resize;
	}

	.point-lt {
		left: 0%;
		top: 0%;
		margin-left: -3rpx;
		margin-top: -3rpx;
		cursor: n-resize;
	}

	/* 裁剪框预览内容 */
	.uni-cropper-viewer {
		position: relative;
		width: 100%;
		height: 100%;
		overflow: hidden;
	}

	.uni-cropper-viewer image {
		position: absolute;
		z-index: 2;
	}
</style>
