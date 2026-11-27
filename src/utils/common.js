export function getEmployeeId(fallbackId) {
  const id = uni.getStorageSync('user_id')
  if (id) return id
  return fallbackId || ''
}