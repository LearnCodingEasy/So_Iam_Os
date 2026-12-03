import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../../Shared/api'
import { getEcosystemSummary } from '../Analytics'

vi.mock('../../Shared/api', () => ({
  default: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

describe('Analytics ecosystem API', () => {
  beforeEach(() => vi.clearAllMocks())

  it('loads the persisted ecosystem summary endpoint', async () => {
    const payload = { source: 'database', ideas: { total: 3 } }
    api.get.mockResolvedValue({ data: payload })
    await expect(getEcosystemSummary()).resolves.toEqual(payload)
    expect(api.get).toHaveBeenCalledWith('/analytics/ecosystem/')
  })
})
