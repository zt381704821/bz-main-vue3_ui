let loadingDepth = 0

export function showLoading(options = {}) {
  loadingDepth += 1
  if (loadingDepth > 1) return
  uni.showLoading({
    title: options.title || '加载中...',
    mask: options.mask !== false
  })
}

export function hideLoading() {
  if (loadingDepth <= 0) return Promise.resolve()
  loadingDepth -= 1
  if (loadingDepth > 0) return Promise.resolve()

  return new Promise((resolve) => {
    uni.hideLoading({
      fail: () => {},
      complete: resolve
    })
  })
}

export async function withLoading(task, options = {}) {
  showLoading(options)
  try {
    return await task()
  } finally {
    await hideLoading()
  }
}

export function resetLoading() {
  loadingDepth = 0
  uni.hideLoading({ fail: () => {} })
}

export function getLoadingDepth() {
  return loadingDepth
}
