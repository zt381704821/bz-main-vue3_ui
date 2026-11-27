import { describe, expect, it } from 'vitest'
import { hasUnuploadedVisitorPhoto } from '@/utils/visitor-photo-contract'

describe('visitor photo submission contract', () => {
  it('rejects local image representations for primary or companion visitors', () => {
    expect(hasUnuploadedVisitorPhoto({ photoUrl: 'data:image/jpeg;base64,abc' }, [])).toBe(true)
    expect(hasUnuploadedVisitorPhoto({}, [{ photoUrl: 'blob:http://localhost/x' }])).toBe(true)
    expect(hasUnuploadedVisitorPhoto({}, [{ photoUrl: 'wxfile://tmp/example.jpg' }])).toBe(true)
  })
  it('accepts an optional photo or an already uploaded path', () => {
    expect(hasUnuploadedVisitorPhoto({ photoUrl: '' }, [{ photoUrl: '2026/09/visitor.jpg' }])).toBe(false)
  })
})
