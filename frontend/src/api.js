import axios from 'axios'

const BASE = '/api'
const api = axios.create({ baseURL: BASE })

// Content
export const getContents = (params) => api.get('/content', { params })
export const getContent = (showId) => api.get(`/content/${showId}`)
export const createContent = (data) => api.post('/content', data)
export const updateContent = (showId, data) => api.put(`/content/${showId}`, data)
export const deleteContent = (showId) => api.delete(`/content/${showId}`)
export const contentByType = () => api.get('/content/stats/by-type')
export const contentByYear = () => api.get('/content/stats/by-year')
export const topWatched = () => api.get('/content/stats/top-watched')

// Users
export const getUsers = (params) => api.get('/users', { params })
export const getUser = (id) => api.get(`/users/${id}`)
export const createUser = (data) => api.post('/users', data)
export const createPremiumUser = (data) => api.post('/users/premium', data)
export const updateUser = (id, data) => api.put(`/users/${id}`, data)
export const deleteUser = (id) => api.delete(`/users/${id}`)
export const usersSummary = () => api.get('/users/stats/summary')

// Actors
export const getActors = (params) => api.get('/actors', { params })
export const getActor = (name) => api.get(`/actors/${encodeURIComponent(name)}`)
export const topActors = () => api.get('/actors/stats/top')

// Directors
export const getDirectors = (params) => api.get('/directors', { params })
export const topDirectors = () => api.get('/directors/stats/top')

// Genres
export const getGenres = (params) => api.get('/genres', { params })
export const topGenres = () => api.get('/genres/stats/top')

// Relations
export const createWatched = (data) => api.post('/relations/watched', data)
export const updateWatched = (userId, showId, rating, liked) =>
  api.put(`/relations/watched/${userId}/${showId}`, null, { params: { rating, liked } })
export const deleteWatched = (userId, showId) =>
  api.delete(`/relations/watched/${userId}/${showId}`)
export const createLikes = (userId, genreName, level, isFavorite) =>
  api.post('/relations/likes', null, { params: { userId, genreName, level, isFavorite } })
export const createFollows = (userId, actorName) =>
  api.post('/relations/follows', null, { params: { userId, actorName } })

// Recommendations
export const getCollaborative = (userId) => api.get(`/recommendations/collaborative/${userId}`)
export const getByGenre = (userId) => api.get(`/recommendations/by-genre/${userId}`)
export const getHybrid = (userId) => api.get(`/recommendations/hybrid/${userId}`)
export const getSimilarContent = (showId) => api.get(`/recommendations/similar-content/${showId}`)
export const getPrecomputed = (userId) => api.get(`/recommendations/precomputed/${userId}`)

// Queries
export const runQuery = (n) => api.get(`/queries/${n}`)

// Data Science
export const computeUserSimilarity = () => api.post('/data-science/user-similarity')
export const computeContentSimilarity = () => api.post('/data-science/content-similarity')
export const saveRecommendations = () => api.post('/data-science/save-recommendations')
export const dsStats = () => api.get('/data-science/stats')

// Upload
export const uploadCSV = (file) => {
  const form = new FormData()
  form.append('file', file)
  return api.post('/upload/csv', form, { headers: { 'Content-Type': 'multipart/form-data' } })
}

// Health
export const healthCheck = () => api.get('/health')
