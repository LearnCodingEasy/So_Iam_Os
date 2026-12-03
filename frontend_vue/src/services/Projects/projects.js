import api from '../Shared/api'
import { domainEndpoints } from '../Shared/endpoints'

const unwrap = (payload) => (Array.isArray(payload) ? payload : payload?.results || [])

export const listProjectsPage = async (params = {}) =>
  (await api.get(domainEndpoints.projects, { params })).data
export const listProjects = async (params = {}) => unwrap(await listProjectsPage(params))
export const getProject = async (id) => (await api.get(`${domainEndpoints.projects}${id}/`)).data
export const createProject = async (payload) =>
  (await api.post(domainEndpoints.projects, payload)).data
export const updateProject = async (id, payload) =>
  (await api.patch(`${domainEndpoints.projects}${id}/`, payload)).data
export const deleteProject = async (id) => {
  await api.delete(`${domainEndpoints.projects}${id}/`)
  return true
}
export const listProjectTasks = async (id) =>
  unwrap((await api.get(`${domainEndpoints.projects}${id}/tasks/`)).data)
export const linkProjectTasks = async (id, task_ids) =>
  (await api.post(`${domainEndpoints.projects}${id}/tasks/`, { task_ids })).data
export const listProjectGoals = async (id) =>
  unwrap((await api.get(`${domainEndpoints.projects}${id}/goals/`)).data)
export const linkProjectGoals = async (id, goal_ids) =>
  (await api.post(`${domainEndpoints.projects}${id}/goals/`, { goal_ids })).data

export default {
  listProjectsPage,
  listProjects,
  getProject,
  createProject,
  updateProject,
  deleteProject,
  listProjectTasks,
  linkProjectTasks,
  listProjectGoals,
  linkProjectGoals,
}
