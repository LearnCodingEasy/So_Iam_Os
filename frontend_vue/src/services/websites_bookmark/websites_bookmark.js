import api from '@/services/Shared/api'

const API_BASE_URL = import.meta.env.VITE_WEBSITES_BOOKMARK_API_URL || '/websites_bookmark/'

function endpoint(path = '') {
  const base = API_BASE_URL.endsWith('/') ? API_BASE_URL : `${API_BASE_URL}/`
  return `${base}${path}`.replace(/\/{2,}/g, '/').replace(':/', '://')
}

function normalizeError(error) {
  const responseData = error?.response?.data
  const message =
    responseData?.detail ||
    responseData?.message ||
    responseData?.error ||
    (typeof responseData === 'string' ? responseData : null) ||
    error?.message ||
    'تعذّر إكمال الطلب.'

  return Object.assign(new Error(message), {
    status: error?.response?.status ?? null,
    data: responseData ?? null,
    originalError: error,
  })
}

async function request(config) {
  try {
    const response = await api(config)
    return response.data
  } catch (error) {
    throw normalizeError(error)
  }
}

function getItemPath(id) {
  if (id === undefined || id === null || id === '') {
    throw new Error('معرّف الإشارة المرجعية مطلوب.')
  }

  return `${encodeURIComponent(id)}/`
}

export const websitesBookmarkService = {
  list(params = {}) {
    return request({
      method: 'get',
      url: endpoint(),
      params: {
        search: params.search || undefined,
        category: params.category || undefined,
        tag: params.tag || undefined,
        folder: params.folder || undefined,
        ordering: params.ordering || undefined,
        is_favorite: params.is_favorite ?? undefined,
        is_archived: params.is_archived ?? undefined,
        page: params.page || undefined,
        page_size: params.page_size || undefined,
      },
    })
  },

  get(id) {
    return request({ method: 'get', url: endpoint(getItemPath(id)) })
  },

  create(payload) {
    return request({ method: 'post', url: endpoint(), data: payload })
  },

  update(id, payload) {
    return request({
      method: 'put',
      url: endpoint(getItemPath(id)),
      data: payload,
    })
  },

  patch(id, payload) {
    return request({
      method: 'patch',
      url: endpoint(getItemPath(id)),
      data: payload,
    })
  },

  remove(id) {
    return request({ method: 'delete', url: endpoint(getItemPath(id)) })
  },

  setFavorite(id, isFavorite) {
    return this.patch(id, { is_favorite: Boolean(isFavorite) })
  },

  setArchived(id, isArchived) {
    return this.patch(id, { is_archived: Boolean(isArchived) })
  },

  setTags(id, tags) {
    return this.patch(id, { tags })
  },

  setFolder(id, folder) {
    return this.patch(id, { folder })
  },
}

export default websitesBookmarkService
