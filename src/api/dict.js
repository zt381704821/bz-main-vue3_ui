import { http } from '@/utils/http'

export function getDicts(dictType) {
  const encodedType = encodeURIComponent(dictType)
  const options = {
    noEmployeeId: true,
    silent: true
  }

  // 单体直连 Controller 路径；失败时回退到 Gateway 的 system StripPrefix 路径。
  return http({
    ...options,
    url: '/dict/data/type/' + encodedType
  }).catch(() => http({
    ...options,
    silent: false,
    url: '/system/dict/data/type/' + encodedType
  }))
}
