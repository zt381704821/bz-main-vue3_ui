export function avatarGeometry(imageWidth, imageHeight, viewportWidth) {
  if (![imageWidth, imageHeight, viewportWidth].every(value => Number.isFinite(value) && value > 0)) return null
  const scale = viewportWidth / Math.max(imageWidth, imageHeight)
  const width = imageWidth * scale
  const height = imageHeight * scale
  const side = Math.min(width, height) * 0.8
  const left = (width - side) / 2
  const top = (height - side) / 2
  return { width, height, left, right: width - side - left, top, bottom: height - side - top, cropWidth: side, cropHeight: side }
}
