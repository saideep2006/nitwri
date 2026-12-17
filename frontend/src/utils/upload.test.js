import { describe, expect, it } from 'vitest'
import { buildUploadQueue, removeUploadAt } from './upload.js'

const file = (name, type = 'image/jpeg', size = 100) => ({ name, type, size })

describe('image upload queue', () => {
  it('keeps only one valid image in single mode', () => {
    const result = buildUploadQueue([file('first.jpg'), file('last.png', 'image/png')], [], 'single')
    expect(result.files.map(x => x.name)).toEqual(['last.png'])
    expect(result.errors).toEqual([])
  })

  it('rejects unsupported and oversized files', () => {
    const result = buildUploadQueue([file('bad.gif', 'image/gif'), file('large.jpg', 'image/jpeg', 13 * 1024 * 1024)])
    expect(result.files).toEqual([])
    expect(result.errors).toHaveLength(2)
  })

  it('deduplicates batch additions and caps batches at 12 images', () => {
    const existing = [file('same.jpg')]
    const incoming = [file('same.jpg'), ...Array.from({ length: 12 }, (_, i) => file(`image-${i}.png`, 'image/png'))]
    const result = buildUploadQueue(incoming, existing)
    expect(result.files).toHaveLength(12)
    expect(result.errors).toContain('A batch can contain at most 12 images.')
  })

  it('removes only the selected queue item', () => {
    expect(removeUploadAt([file('a.jpg'), file('b.jpg')], 0).map(x => x.name)).toEqual(['b.jpg'])
  })
})
