import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../../Shared/api'
import {
  analyzeIdea,
  convertIdeaToGoal,
  createIdeaProject,
  createIdeaContent,
} from '../ideas'

vi.mock('../../Shared/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
  },
}))

describe('Ideas API service', () => {
  beforeEach(() => vi.clearAllMocks())

  it('requests AI analysis without sending approval or execution flags', async () => {
    api.post.mockResolvedValue({ data: { success: true, proposal: { summary: 'proposal' } } })
    await analyzeIdea(7)
    expect(api.post).toHaveBeenCalledWith('/ideas/7/analyze/', {})
  })

  it('sends explicit confirmation for Goal conversion', async () => {
    api.post.mockResolvedValue({ data: { created: true } })
    await convertIdeaToGoal(7, { title: 'Approved goal' })
    expect(api.post).toHaveBeenCalledWith('/ideas/7/convert-to-goal/', {
      confirm: true,
      goal: { title: 'Approved goal' },
    })
  })

  it('sends explicit confirmation and selected tasks for Project creation', async () => {
    api.post.mockResolvedValue({ data: { created: true } })
    const project = { title: 'Approved project', tasks: [{ title: 'First task' }] }
    await createIdeaProject(7, project)
    expect(api.post).toHaveBeenCalledWith('/ideas/7/create-project/', {
      confirm: true,
      project,
    })
  })

  it('requires explicit confirmation when creating Marketing content', async () => {
    api.post.mockResolvedValue({ data: { created: true } })
    const content = { title: 'Draft', body: 'Body', content_type: 'post' }
    await createIdeaContent(7, content)
    expect(api.post).toHaveBeenCalledWith('/ideas/7/create-content/', {
      confirm: true,
      content,
    })
  })
})
