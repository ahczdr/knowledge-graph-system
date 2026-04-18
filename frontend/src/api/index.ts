import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' }
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use((response) => response.data, (error) => {
  if (error.response?.status === 401) {
    localStorage.removeItem('access_token')
    window.location.href = '/login'
  }
  return Promise.reject(error)
})

export const userApi = {
  login: (username: string, password: string) => api.post('/users/login', new URLSearchParams({ username, password }), { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }),
  register: (data: any) => api.post('/users/register', data),
  getCurrentUser: () => api.get('/users/me')
}

export const documentApi = {
  list: (params?: any) => api.get('/documents/', { params }),
  get: (id: number) => api.get(`/documents/${id}`),
  create: (data: FormData) => api.post('/documents/', data, { headers: { 'Content-Type': 'multipart/form-data' } }),
  delete: (id: number) => api.delete(`/documents/${id}`),
  search: (q: string, params?: any) => api.get('/documents/search/', { params: { q, ...params } })
}

export const kgApi = {
  createEntity: (data: any) => api.post('/kg/entities', data),
  listEntities: (params?: any) => api.get('/kg/entities', { params }),
  createRelation: (data: any) => api.post('/kg/relations', data),
  listRelations: (params?: any) => api.get('/kg/relations', { params }),
  getGraph: (params?: any) => api.get('/kg/graph', { params }),
  getEntityTypes: () => api.get('/kg/entity-types')
}

export const qaApi = {
  chat: (data: any) => api.post('/qa/chat', data),
  getStatus: () => api.get('/qa/status')
}

export default api