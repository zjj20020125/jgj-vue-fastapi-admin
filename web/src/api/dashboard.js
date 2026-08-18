import { request } from '@/utils'

export const dashboardApi = {
  getOverview: () => request.get('/dashboard/overview'),
}
