import { getApplyList } from '@/api/attendance/apply'
import { setMessageBadgeTotal } from '@/utils/tabbar'

/**
 * 拉取「待办消息」总数并同步到 TabBar 角标。
 * 登录成功、消息页显示时调用；失败静默处理，不影响主流程。
 */
export async function refreshPendingBadge() {
  try {
    const res = await getApplyList({ scope: 'approve', status: 'pending', page: 1, pageSize: 1 }, true)
    if (!res || res.code !== 200 || !res.data) return
    const total = Number(res.data.total)
    if (!Number.isFinite(total) || total < 0) return
    setMessageBadgeTotal(total)
  } catch (e) {
    // 静默失败：角标保持上一次的值
  }
}
