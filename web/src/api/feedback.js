import { request } from '@/utils'

export default {
  createProblem: (data = {}) => request.post('/feedback/problems', data),
  getProblemFilters: () => request.get('/feedback/filters'),
  getProblemStats: (params = {}) => request.get('/feedback/stats', { params }),
  getProblemList: (params = {}) => request.get('/feedback/problems', { params }),
  getProblemDetail: (problem_id) => request.get(`/feedback/problems/${problem_id}`),
}
