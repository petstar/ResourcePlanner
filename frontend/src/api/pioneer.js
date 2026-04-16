import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api/pioneers',
  headers: {
    'Content-Type': 'application/json'
  }
})

export default {
  getPioneers() {
    return apiClient.get('/')
  },
  getPioneer(id) {
    return apiClient.get(`/${id}`)
  },
  createPioneer(data) {
    return apiClient.post('/', data)
  },
  upsertPioneer(data) {
    return apiClient.post('/upsert', data)
  },
  updatePioneer(id, data) {
    return apiClient.put(`/${id}`, data)
  },
  deletePioneer(id) {
    return apiClient.delete(`/${id}`)
  },
  getPioneersByFte(fteId) {
    return apiClient.get(`/by-fte/${fteId}`)
  },
  getPioneersByTeam(teamId) {
    return apiClient.get(`/by-team/${teamId}`)
  },
  getPioneersByProject(projectId) {
    return apiClient.get(`/by-project/${projectId}`)
  },
  getFteReport(fteId) {
    return apiClient.get(`/report/fte/${fteId}`)
  },
  getTeamReport(teamId) {
    return apiClient.get(`/report/team/${teamId}`)
  },
  generateAllocation(data) {
    return apiClient.post('/generator', data)
  }
}