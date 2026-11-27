import { describe, expect, it } from 'vitest'
import {
  getImageExtension,
  isSupportedImageExtension
} from '@/utils/image-base64'

describe('image base64 helpers', () => {
  it('prefers the selected file name when resolving extension', () => {
    expect(getImageExtension('/tmp/image.tmp', { name: 'avatar.PNG' })).toBe('png')
  })

  it('rejects formats unsupported by the business contract', () => {
    expect(isSupportedImageExtension('jpg')).toBe(true)
    expect(isSupportedImageExtension('png')).toBe(true)
    expect(isSupportedImageExtension('webp')).toBe(false)
    expect(isSupportedImageExtension('heic')).toBe(false)
  })
})
