import api from '../Shared/api'
import { endpoints } from '../Shared/endpoints'

const e = endpoints.social

export const listConversations = async () => (await api.get(e.conversations)).data
export const startConversation = async (userId) =>
  (await api.post(e.conversations, { user: userId })).data
export const getConversation = async (id) => (await api.get(e.conversation(id))).data

/** `params`: { after, before, limit } — `after` is what polling uses. */
export const listMessages = async (id, params = {}) => {
  const clean = Object.fromEntries(
    Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== ''),
  )
  return (await api.get(e.conversationMessages(id), { params: clean })).data
}
export const sendMessage = async (id, content) =>
  (await api.post(e.conversationMessages(id), { content })).data
export const markConversationRead = async (id, upTo) =>
  (await api.post(e.conversationRead(id), upTo ? { up_to: upTo } : {})).data
export const getUnreadSummary = async () => (await api.get(e.unreadMessages)).data

export const listBlocks = async () => (await api.get(e.blocks)).data
export const blockUser = async (userId) => (await api.post(e.blocks, { user: userId })).data
export const unblockUser = async (userId) => {
  await api.delete(e.unblock(userId))
  return true
}
