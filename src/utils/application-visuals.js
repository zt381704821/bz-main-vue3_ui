const APPLICATION_VISUALS = {
  leave: {
    icon: 'leave',
    bg: 'linear-gradient(135deg, #0B63CE, #3DA5E8)'
  },
  supplement: {
    icon: 'clock-refresh',
    bg: 'linear-gradient(135deg, #F59E0B, #F97316)'
  },
  overtime: {
    icon: 'clock-plus',
    bg: 'linear-gradient(135deg, #6366F1, #8B5CF6)'
  },
  business_trip: {
    icon: 'briefcase',
    bg: 'linear-gradient(135deg, #2563EB, #4F46E5)'
  },
  outside: {
    icon: 'route',
    bg: 'linear-gradient(135deg, #0891B2, #06B6D4)'
  },
  official_outing: {
    icon: 'route',
    bg: 'linear-gradient(135deg, #0891B2, #06B6D4)'
  },
  compensatory_leave: {
    icon: 'calendar-check',
    bg: 'linear-gradient(135deg, #16A34A, #22C55E)'
  },
  shift_swap: {
    icon: 'swap',
    bg: 'linear-gradient(135deg, #0F766E, #14B8A6)'
  }
}

const FALLBACK_VISUALS = [
  { icon: 'clipboard', bg: 'linear-gradient(135deg, #0B63CE, #3DA5E8)' },
  { icon: 'calendar-check', bg: 'linear-gradient(135deg, #16A34A, #22C55E)' },
  { icon: 'briefcase', bg: 'linear-gradient(135deg, #2563EB, #4F46E5)' }
]

function inferApplicationType(item) {
  const explicit = String((item && item.applicationType) || '').toLowerCase()
  if (APPLICATION_VISUALS[explicit]) return explicit

  const label = String(
    (item && (item.applicationTypeLabel || item.typeName || item.name || item.categoryName)) || ''
  )
  if (/请假|休假/.test(label)) return 'leave'
  if (/补卡|补签/.test(label)) return 'supplement'
  if (/加班/.test(label)) return 'overtime'
  if (/出差/.test(label)) return 'business_trip'
  if (/外出|公出/.test(label)) return 'outside'
  if (/调休/.test(label)) return 'compensatory_leave'
  if (/调班|换班/.test(label)) return 'shift_swap'
  return ''
}

export function applicationVisual(item, index = 0) {
  const type = inferApplicationType(item)
  return APPLICATION_VISUALS[type] || FALLBACK_VISUALS[index % FALLBACK_VISUALS.length]
}
