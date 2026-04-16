import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api'
})

export default {
  getRoles() {
    return api.get('/roles/')
  },
  getRole(id) {
    return api.get(`/roles/${id}`)
  },
  createRole(data) {
    return api.post('/roles/', data)
  },
  updateRole(id, data) {
    return api.put(`/roles/${id}`, data)
  },
  deleteRole(id) {
    return api.delete(`/roles/${id}`)
  }
}