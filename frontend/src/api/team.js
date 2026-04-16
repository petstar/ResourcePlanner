import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json'
  }
})

export default {
  getTeams() {
    return apiClient.get('/teams/')
  },
  getTeam(id) {
    return apiClient.get(`/teams/${id}`)
  },
  createTeam(data) {
    return apiClient.post('/teams/', data)
  },
  updateTeam(id, data) {
    return apiClient.put(`/teams/${id}`, data)
  },
  deleteTeam(id) {
    return apiClient.delete(`/teams/${id}`)
  }
}
