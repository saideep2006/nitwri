export const MAX_IMAGE_BYTES = 12 * 1024 * 1024
export const MAX_IMAGE_COUNT = 12
export const SUPPORTED_IMAGE_TYPES = ['image/jpeg', 'image/png']

export function buildUploadQueue(incoming, existing = [], mode = 'multiple') {
  const errors = []
  const valid = []
  for (const file of Array.from(incoming || [])) {
    if (!SUPPORTED_IMAGE_TYPES.includes(file.type)) {
      errors.push(`${file.name}: choose a JPG or PNG image.`)
    } else if (file.size > MAX_IMAGE_BYTES) {
      errors.push(`${file.name}: file exceeds the 12 MB limit.`)
    } else {
      valid.push(file)
    }
  }
  const additions = mode === 'single'
    ? valid.slice(-1)
    : valid.filter(file => !existing.some(old => old.name === file.name && old.size === file.size))
  let files = mode === 'single' ? additions : [...existing, ...additions]
  if (files.length > MAX_IMAGE_COUNT) {
    errors.push('A batch can contain at most 12 images.')
    files = files.slice(0, MAX_IMAGE_COUNT)
  }
  return { files, errors }
}

export function removeUploadAt(files, index) {
  return files.filter((_, current) => current !== index)
}
