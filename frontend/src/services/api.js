import axios from 'axios'
const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? (import.meta.env.DEV ? 'http://127.0.0.1:8000' : '')
const api = axios.create({ baseURL: apiBaseUrl })
export async function analyzeImages(files, mode, threshold, transforms, onUploadProgress) {
  const body = new FormData()
  files.forEach(file => body.append('images', file, file.name))
  body.append('analysis_mode', mode)
  body.append('confidence_threshold', String(threshold))
  body.append('transformations', JSON.stringify(transforms))
  const { data } = await api.post('/api/analyze', body, { onUploadProgress: e => onUploadProgress?.(e.total ? Math.round(e.loaded / e.total * 100) : 0) })
  return data
}
export async function health() { return (await api.get('/api/health')).data }
export async function downloadReport(id) {
  const response = await api.get(`/api/reports/${id}`, { responseType: 'blob' })
  const url = URL.createObjectURL(response.data)
  const anchor = document.createElement('a'); anchor.href = url; anchor.download = `visionguard-${id.slice(0, 8)}.pdf`; anchor.click(); URL.revokeObjectURL(url)
}
export function errorMessage(error) { return error?.response?.data?.detail || error?.message || 'Something went wrong. Please try again.' }

