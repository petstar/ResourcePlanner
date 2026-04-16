import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api/projects',
  headers: {
    'Content-Type': 'application/json'
  }
})

export default {
  getProjects() {
    return apiClient.get('/')
  },
  getProject(id) {
    return apiClient.get(`/${id}`)
  },
  createProject(data) {
    return apiClient.post('/', data)
  },
  updateProject(id, data) {
    return apiClient.put(`/${id}`, data)
  },
  deleteProject(id) {
    return apiClient.delete(`/${id}`)
  }
}