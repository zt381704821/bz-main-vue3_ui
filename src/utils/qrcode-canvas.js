/**
 * 小程序端二维码绘制工具（基于 qrcode-generator，MIT）
 * 仅依赖 canvas 旧版 API（canvas-id + createCanvasContext），无需 npm 依赖。
 */
import qrcode from '@/utils/qrcode'

/**
 * 生成二维码模型，自动选择最小可用版本
 * @param {string} text 二维码内容
 * @param {string} level 纠错等级 'L' | 'M' | 'Q' | 'H'
 */
function createQrModel(text, level) {
  const ec = level || 'M'
  for (let t = 1; t <= 40; t += 1) {
    try {
      const qr = qrcode(t, ec)
      qr.addData(String(text))
      qr.make()
      return qr
    } catch (e) {
      // 当前版本容量不足，继续尝试更大的版本
      if (String(e).indexOf('code length overflow') < 0) throw e
    }
  }
  throw new Error('qrcode: content too long')
}

/**
 * 在 canvas 上绘制二维码
 * @param {string} canvasId canvas-id
 * @param {string} text 二维码内容
 * @param {number} size 画布边长（px）
 * @param {object} ctx 画布上下文，不传则内部创建
 */
export function drawQrCode(canvasId, text, size, ctx) {
  const model = createQrModel(text)
  const count = model.getModuleCount()
  const margin = 2
  const total = count + margin * 2
  const cell = size / total
  const context = ctx || uni.createCanvasContext(canvasId)

  context.setFillStyle('#FFFFFF')
  context.fillRect(0, 0, size, size)
  context.setFillStyle('#000000')
  for (let r = 0; r < count; r += 1) {
    for (let c = 0; c < count; c += 1) {
      if (model.isDark(r, c)) {
        context.fillRect(
          Math.round((c + margin) * cell),
          Math.round((r + margin) * cell),
          Math.ceil(cell),
          Math.ceil(cell)
        )
      }
    }
  }
  context.draw()
}
