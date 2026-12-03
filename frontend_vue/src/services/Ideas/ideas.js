import api from '../Shared/api'
import { endpoints } from '../Shared/endpoints'

const unwrap = (payload) => (Array.isArray(payload) ? payload : payload?.results || [])

export const listIdeasPage = async (params = {}) =>
  (await api.get(endpoints.ideas.list, { params })).data
export const listIdeas = async (params = {}) => unwrap(await listIdeasPage(params))
export const getIdea = async (id) => (await api.get(endpoints.ideas.detail(id))).data
export const createIdea = async (payload) =>
  (await api.post(endpoints.ideas.list, payload)).data
export const updateIdea = async (id, payload) =>
  (await api.patch(endpoints.ideas.detail(id), payload)).data
export const deleteIdea = async (id) => {
  await api.delete(endpoints.ideas.detail(id))
  return true
}
export const analyzeIdea = async (id) =>
  (await api.post(endpoints.ideas.analyze(id), {})).data
export const approveIdeaProposal = async (id, fields) =>
  (await api.post(endpoints.ideas.approveProposal(id), { confirm: true, fields })).data
export const convertIdeaToGoal = async (id, goal = {}) =>
  (await api.post(endpoints.ideas.convertToGoal(id), { confirm: true, goal })).data
export const createIdeaProject = async (id, project = {}) =>
  (await api.post(endpoints.ideas.createProject(id), { confirm: true, project })).data
export const createIdeaContent = async (id, content = {}) =>
  (await api.post(endpoints.ideas.createContent(id), { confirm: true, content })).data
export const archiveIdea = async (id) =>
  (await api.post(endpoints.ideas.archive(id), {})).data
export const restoreIdea = async (id) =>
  (await api.post(endpoints.ideas.restore(id), {})).data

export default {
  listIdeasPage, listIdeas, getIdea, createIdea, updateIdea, deleteIdea,
  analyzeIdea, approveIdeaProposal, convertIdeaToGoal, createIdeaProject, createIdeaContent,
  archiveIdea, restoreIdea,
}
