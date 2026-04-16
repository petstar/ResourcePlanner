import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json'
  }
})

export default {
  getFTES() {
    return apiClient.get('/ftes/')
  },
  getFTE(id) {
    return apiClient.get(`/ftes/${id}`)
  },
  createFTE(data) {
    return apiClient.post('/ftes/', data)
  },
  updateFTE(id, data) {
    return apiClient.put(`/ftes/${id}`, data)
  },
  deleteFTE(id) {
    return apiClient.delete(`/ftes/${id}`)
  }
}
