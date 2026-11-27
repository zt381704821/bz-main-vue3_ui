// Build-time selection keeps the same identity and authentication flows in every theme.
const requested = String(import.meta.env.VITE_LOGIN_STYLE || 'C').toUpperCase()
export const loginVisualStyle = ['A', 'B', 'C'].includes(requested) ? requested : 'C'
export const loginVisual = {
  A: '/static/images/cosco-login/light-ribbon.webp',
  B: '/static/images/cosco-login/enterprise-blue.webp',
  C: '/static/images/cosco-login/space-ribbon.webp'
}[loginVisualStyle]
