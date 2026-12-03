import api from '../Shared/api'
import { endpoints } from '../Shared/endpoints'

const e = endpoints.social

// Drop empty filter values so "cleared" filters are never sent to the API.
export const cleanParams = (params = {}) =>
  Object.fromEntries(
    Object.entries(params).filter(([, v]) => v !== '' && v !== null && v !== undefined),
  )

export const listPeople = async (params = {}) =>
  (await api.get(e.people, { params: cleanParams(params) })).data
export const getPeopleFacets = async () => (await api.get(e.peopleFacets)).data
export const createPerson = async (payload) => (await api.post(e.people, payload)).data
export const updatePerson = async (id, payload) => (await api.patch(e.person(id), payload)).data
export const archivePerson = async (id) => (await api.post(e.personArchive(id), {})).data
export const restorePerson = async (id) => (await api.post(e.personRestore(id), {})).data
export const deletePerson = async (id) => {
  await api.delete(e.person(id))
  return true
}

export const listCategories = async () => (await api.get(e.categories)).data
export const createCategory = async (payload) => (await api.post(e.categories, payload)).data
export const updateCategory = async (id, payload) => (await api.patch(e.category(id), payload)).data
export const archiveCategory = async (id) => (await api.post(e.categoryArchive(id), {})).data

/**
 * Turn an Axios/DRF error into `{ fields: {name: 'msg'}, message }` so forms can show
 * per-field messages and a generic fallback.
 */
export const parseApiError = (error) => {
  const data = error?.response?.data
  const fields = {}
  let message = ''
  if (data && typeof data === 'object' && !Array.isArray(data)) {
    for (const [key, value] of Object.entries(data)) {
      const text = Array.isArray(value) ? value.join(' ') : String(value)
      if (key === 'detail' || key === 'non_field_errors') message = text
      else fields[key] = text
    }
  }
  if (!message && !Object.keys(fields).length) {
    message = error?.response
      ? 'The server could not complete the request. Please try again.'
      : 'Network problem. Check your connection and try again.'
  }
  return { fields, message }
}
