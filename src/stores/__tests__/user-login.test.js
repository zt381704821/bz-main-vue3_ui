import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { staffLogin } from '@/api/auth'
import { useUserStore } from '@/stores/user'

vi.mock('@/api/auth', () => ({ staffLogin: vi.fn(), staffLogout: vi.fn(), getStaffProfile: vi.fn() }))

beforeEach(() => {
  const storage = new Map()
  globalThis.uni = {
    getStorageSync: vi.fn(key => storage.get(key) || ''),
    setStorageSync: vi.fn((key, value) => storage.set(key, value)),
    removeStorageSync: vi.fn(key => storage.delete(key))
  }
  setActivePinia(createPinia())
})

describe('staff login', () => {
  it('rejects a successful response that does not contain a token', async () => {
    staffLogin.mockResolvedValue({ code: 200, data: { user: { name: 'Example' } } })
    const user = useUserStore()
    await expect(user.loginByStaff({ username: 'test', password: 'test' })).rejects.toThrow()
    expect(user.token).toBe('')
    expect(uni.setStorageSync).not.toHaveBeenCalled()
  })

  it('persists a returned token and profile', async () => {
    staffLogin.mockResolvedValue({ code: 200, data: { token: 'test-token', user: { id: 1, name: 'Example' } } })
    const user = useUserStore()
    await user.loginByStaff({ username: 'test', password: 'test' })
    expect(user.token).toBe('test-token')
    expect(user.name).toBe('Example')
  })
})
