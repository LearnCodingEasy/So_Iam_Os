import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../../Shared/api'
import {
  blockUser,
  getUnreadSummary,
  listBlocks,
  listConversations,
  listMessages,
  markConversationRead,
  sendMessage,
  startConversation,
  unblockUser,
} from '../messages'

vi.mock('../../Shared/api', () => ({
  default: { get: vi.fn(), post: vi.fn(), delete: vi.fn() },
}))

describe('Social messages API service', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    api.get.mockResolvedValue({ data: [] })
    api.post.mockResolvedValue({ data: {} })
    api.delete.mockResolvedValue({})
  })

  it('calls the documented conversation endpoints', async () => {
    await listConversations()
    await startConversation('u1')
    await sendMessage('c1', 'hi')
    await getUnreadSummary()
    expect(api.get).toHaveBeenCalledWith('/social/conversations/')
    expect(api.post).toHaveBeenCalledWith('/social/conversations/', { user: 'u1' })
    expect(api.post).toHaveBeenCalledWith('/social/conversations/c1/messages/', { content: 'hi' })
    expect(api.get).toHaveBeenCalledWith('/social/messages/unread-count/')
  })

  it('only sends the paging params that are set (polling uses `after`)', async () => {
    await listMessages('c1', { after: 7, before: undefined, limit: '' })
    expect(api.get).toHaveBeenCalledWith('/social/conversations/c1/messages/', {
      params: { after: 7 },
    })
    await listMessages('c1')
    expect(api.get).toHaveBeenLastCalledWith('/social/conversations/c1/messages/', { params: {} })
  })

  it('marks read with or without an explicit marker', async () => {
    await markConversationRead('c1', 9)
    expect(api.post).toHaveBeenCalledWith('/social/conversations/c1/read/', { up_to: 9 })
    await markConversationRead('c1')
    expect(api.post).toHaveBeenLastCalledWith('/social/conversations/c1/read/', {})
  })

  it('blocks and unblocks users', async () => {
    await listBlocks()
    await blockUser('u2')
    expect(await unblockUser('u2')).toBe(true)
    expect(api.post).toHaveBeenCalledWith('/social/blocks/', { user: 'u2' })
    expect(api.delete).toHaveBeenCalledWith('/social/blocks/u2/')
  })
})
