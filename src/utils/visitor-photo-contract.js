export function hasUnuploadedVisitorPhoto(visitor, companions = []) {
  return [visitor, ...companions].some(person =>
    /^(data:|blob:|wxfile:|file:)/i.test(String(person?.photoUrl || '').trim())
  )
}
