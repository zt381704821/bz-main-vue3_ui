const UNSUPPORTED_IMAGE_EXTENSIONS = new Set([
  'gif',
  'bmp',
  'webp',
  'heic',
  'tif',
  'tiff'
])

export function getImageExtension(path, file = {}) {
  const source = file.name || path || ''
  return String(source).split('.').pop().toLowerCase()
}

export function isSupportedImageExtension(extension) {
  return !UNSUPPORTED_IMAGE_EXTENSIONS.has(String(extension || '').toLowerCase())
}

function readFileAsBase64Native(filePath) {
  return new Promise((resolve, reject) => {
    uni.getFileSystemManager().readFile({
      filePath,
      encoding: 'base64',
      success: (result) => resolve(String(result.data || '')),
      fail: reject
    })
  })
}

// H5：chooseImage 返回的是 blob 临时地址，只能用 FileReader 读取
function readFileAsBase64H5(filePath) {
  return fetch(filePath)
    .then((res) => res.blob())
    .then((blob) => new Promise((resolve, reject) => {
      const reader = new FileReader()
      reader.onload = () => {
        const result = String(reader.result || '')
        const comma = result.indexOf(',')
        resolve(comma >= 0 ? result.slice(comma + 1) : result)
      }
      reader.onerror = () => reject(new Error('读取图片失败'))
      reader.readAsDataURL(blob)
    }))
}

function readFileAsBase64(filePath) {
  if (typeof uni.getFileSystemManager === 'function') {
    return readFileAsBase64Native(filePath)
  }
  return readFileAsBase64H5(filePath)
}

function compressJpeg(filePath) {
  return new Promise((resolve) => {
    // H5 不支持 compressImage，直接使用原图
    if (typeof uni.compressImage !== 'function') {
      resolve(filePath)
      return
    }
    uni.compressImage({
      src: filePath,
      quality: 60,
      success: (result) => resolve(result.tempFilePath),
      fail: () => resolve(filePath)
    })
  })
}

export async function imagePathToDataUri(filePath, extension) {
  const normalized = String(extension || '').toLowerCase() === 'png' ? 'png' : 'jpg'
  const targetPath = normalized === 'png' ? filePath : await compressJpeg(filePath)
  const base64 = await readFileAsBase64(targetPath)
  const mimeType = normalized === 'png' ? 'image/png' : 'image/jpeg'
  return {
    dataUri: `data:${mimeType};base64,${base64}`,
    sizeKb: Math.round(base64.length / 1024)
  }
}
