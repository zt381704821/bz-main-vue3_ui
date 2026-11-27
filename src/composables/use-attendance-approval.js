import { approveApply, rejectApply } from '@/api/attendance/apply'
import { withLoading } from '@/composables/use-loading'

function resolveValue(value) {
  if (typeof value === 'function') return value()
  if (value && typeof value === 'object' && 'value' in value) return value.value
  return value
}

export function useAttendanceApproval(options = {}) {
  function buildPayload(remark) {
    const payload = { remark }
    const employeeId = resolveValue(options.employeeId)
    if (employeeId !== undefined && employeeId !== null && employeeId !== '') {
      payload.employeeId = employeeId
    }
    return payload
  }

  async function run(item, action, remark) {
    if (!item || !item.id) return false
    const request = action === 'approve' ? approveApply : rejectApply
    await withLoading(
      () => request(item.id, buildPayload(remark)),
      { title: '处理中...', mask: true }
    )
    uni.showToast({
      title: action === 'approve' ? '已通过' : '已驳回',
      icon: 'success'
    })
    if (typeof options.onSuccess === 'function') {
      await options.onSuccess(action, item)
    }
    return true
  }

  function promptApprove(item) {
    if (!item || !item.id) return
    uni.showModal({
      title: '审批通过',
      content: '确定通过该申请吗？',
      confirmText: '通过',
      confirmColor: '#4CAF50',
      success: async (result) => {
        if (!result.confirm) return
        try {
          await run(item, 'approve', options.passRemark || '同意')
        } catch (error) {}
      }
    })
  }

  function promptReject(item) {
    if (!item || !item.id) return
    uni.showModal({
      title: '驳回申请',
      editable: true,
      placeholderText: '请填写拒绝原因',
      confirmText: '驳回',
      confirmColor: '#FF5252',
      success: async (result) => {
        if (!result.confirm) return
        const remark = String(result.content || '').trim()
        if (!remark) {
          uni.showToast({ title: '请填写拒绝原因', icon: 'none' })
          return
        }
        try {
          await run(item, 'reject', remark)
        } catch (error) {}
      }
    })
  }

  return {
    approve: (item, remark = options.passRemark || '同意') => run(item, 'approve', remark),
    reject: (item, remark) => run(item, 'reject', String(remark || '').trim()),
    promptApprove,
    promptReject
  }
}
