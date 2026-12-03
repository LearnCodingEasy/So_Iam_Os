import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../../Shared/api'
import {
  archiveCategory,
  archivePerson,
  cleanParams,
  createCategory,
  createPerson,
  deletePerson,
  getPeopleFacets,
  listCategories,
  listPeople,
  parseApiError,
  restorePerson,
  updateCategory,
  updatePerson,
} from '../people'

vi.mock('../../Shared/api', () => ({
  default: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

describe('Social people API service', () => {
  beforeEach(() => vi.clearAllMocks())

  it('drops empty filters so cleared filters are never sent', async () => {
    api.get.mockResolvedValue({ data: [] })
    await listPeople({
      search: 'ahm',
      platform: '',
      tag: null,
      category: 'none',
      archived: undefined,
    })
    expect(api.get).toHaveBeenCalledWith('/social/people/', {
      params: { search: 'ahm', category: 'none' },
    })
    expect(cleanParams({ a: '', b: 0, c: false })).toEqual({ b: 0, c: false })
  })

  it('calls the documented people endpoints', async () => {
    api.get.mockResolvedValue({ data: {} })
    api.post.mockResolvedValue({ data: {} })
    api.patch.mockResolvedValue({ data: {} })
    api.delete.mockResolvedValue({})
    await createPerson({ name: 'A' })
    await updatePerson(4, { name: 'B' })
    await archivePerson(4)
    await restorePerson(4)
    expect(await deletePerson(4)).toBe(true)
    await getPeopleFacets()
    expect(api.post).toHaveBeenNthCalledWith(1, '/social/people/', { name: 'A' })
    expect(api.patch).toHaveBeenCalledWith('/social/people/4/', { name: 'B' })
    expect(api.post).toHaveBeenCalledWith('/social/people/4/archive/', {})
    expect(api.post).toHaveBeenCalledWith('/social/people/4/restore/', {})
    expect(api.delete).toHaveBeenCalledWith('/social/people/4/')
    expect(api.get).toHaveBeenCalledWith('/social/people/facets/')
  })

  it('calls the documented section endpoints', async () => {
    api.get.mockResolvedValue({ data: [] })
    api.post.mockResolvedValue({ data: {} })
    api.patch.mockResolvedValue({ data: {} })
    await listCategories()
    await createCategory({ name: 'Mentors' })
    await updateCategory(2, { name: 'Advisors' })
    await archiveCategory(2)
    expect(api.get).toHaveBeenCalledWith('/social/categories/')
    expect(api.post).toHaveBeenCalledWith('/social/categories/', { name: 'Mentors' })
    expect(api.patch).toHaveBeenCalledWith('/social/categories/2/', { name: 'Advisors' })
    expect(api.post).toHaveBeenCalledWith('/social/categories/2/archive/', {})
  })

  it('parses DRF validation errors into field messages', () => {
    const { fields, message } = parseApiError({
      response: { data: { name: ['Required.'], profile_url: ['Bad link.', 'Again.'] } },
    })
    expect(fields).toEqual({ name: 'Required.', profile_url: 'Bad link. Again.' })
    expect(message).toBe('')
    expect(
      parseApiError({ response: { data: { detail: 'Archive this person first.' } } }).message,
    ).toBe('Archive this person first.')
    expect(parseApiError({}).message).toMatch(/network/i)
    expect(parseApiError({ response: { status: 500, data: '<html>' } }).message).toMatch(/server/i)
  })
})
