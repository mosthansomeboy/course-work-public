/**
 * 本地存储封装：观看历史 / 收藏 / 搜索历史
 * 统一在这里做去重、容量上限与过期清理，避免各页面重复实现
 */
const HISTORY_KEY = 'watch_history'
const FAVORITE_KEY = 'favorite_list'
const SEARCH_KEY = 'search_history'

const HISTORY_LIMIT = 60
const FAVORITE_LIMIT = 200
const SEARCH_LIMIT = 12

/** 安全读取数组，脏数据直接丢弃 */
function readArray(key) {
  try {
    const value = wx.getStorageSync(key)
    return Array.isArray(value) ? value : []
  } catch (e) {
    console.warn('[storage] read fail', key, e)
    return []
  }
}

function writeArray(key, list) {
  try {
    wx.setStorageSync(key, list)
  } catch (e) {
    console.warn('[storage] write fail', key, e)
  }
}

/* ------------------------- 观看历史 ------------------------- */

/** 读取全部历史（按更新时间倒序） */
function getHistory() {
  return readArray(HISTORY_KEY).sort((a, b) => b.updatedAt - a.updatedAt)
}

/** 查询某部影片的观看记录 */
function findHistory(videoId) {
  return getHistory().find((item) => item.videoId === videoId) || null
}

/**
 * 写入 / 更新一条观看记录
 * @param {object} payload { videoId, title, cover, episodeIndex, episodeTitle, progress, duration }
 */
function upsertHistory(payload) {
  if (!payload || !payload.videoId) return
  const list = readArray(HISTORY_KEY).filter((item) => item.videoId !== payload.videoId)
  list.unshift({
    videoId: payload.videoId,
    title: payload.title || '',
    cover: payload.cover || '',
    episodeIndex: payload.episodeIndex || 0,
    episodeTitle: payload.episodeTitle || '',
    progress: Math.max(0, Math.floor(payload.progress || 0)),
    duration: Math.max(0, Math.floor(payload.duration || 0)),
    updatedAt: Date.now()
  })
  writeArray(HISTORY_KEY, list.slice(0, HISTORY_LIMIT))
}

/** 只更新播放进度，不改变排序（用于 timeupdate 高频写入） */
function updateProgress(videoId, progress, duration) {
  const list = readArray(HISTORY_KEY)
  const target = list.find((item) => item.videoId === videoId)
  if (!target) return
  target.progress = Math.max(0, Math.floor(progress || 0))
  target.duration = Math.max(0, Math.floor(duration || target.duration || 0))
  writeArray(HISTORY_KEY, list)
}

/** 删除单条历史 */
function removeHistory(videoId) {
  writeArray(
    HISTORY_KEY,
    readArray(HISTORY_KEY).filter((item) => item.videoId !== videoId)
  )
}

/** 清空历史 */
function clearHistory() {
  wx.removeStorageSync(HISTORY_KEY)
}

/** 清理超过 N 天的历史记录 */
function pruneExpiredHistory(days) {
  const deadline = Date.now() - (Number(days) || 30) * 24 * 60 * 60 * 1000
  const list = readArray(HISTORY_KEY).filter((item) => item.updatedAt >= deadline)
  writeArray(HISTORY_KEY, list)
}

/* ------------------------- 收藏 ------------------------- */

function getFavorites() {
  return readArray(FAVORITE_KEY).sort((a, b) => b.createdAt - a.createdAt)
}

function isFavorite(videoId) {
  return getFavorites().some((item) => item.videoId === videoId)
}

/**
 * 切换收藏状态
 * @returns {boolean} 切换后的收藏状态，true 表示已收藏
 */
function toggleFavorite(video) {
  if (!video || !video.id) return false
  const list = readArray(FAVORITE_KEY)
  const index = list.findIndex((item) => item.videoId === video.id)
  if (index >= 0) {
    list.splice(index, 1)
    writeArray(FAVORITE_KEY, list)
    return false
  }
  list.unshift({
    videoId: video.id,
    title: video.title,
    cover: video.cover,
    score: video.score,
    tags: video.tags || [],
    createdAt: Date.now()
  })
  writeArray(FAVORITE_KEY, list.slice(0, FAVORITE_LIMIT))
  return true
}

function clearFavorites() {
  wx.removeStorageSync(FAVORITE_KEY)
}

/* ------------------------- 搜索历史 ------------------------- */

function getSearchHistory() {
  return readArray(SEARCH_KEY)
}

function addSearchHistory(keyword) {
  const word = String(keyword || '').trim()
  if (!word) return
  const list = readArray(SEARCH_KEY).filter((item) => item !== word)
  list.unshift(word)
  writeArray(SEARCH_KEY, list.slice(0, SEARCH_LIMIT))
}

function clearSearchHistory() {
  wx.removeStorageSync(SEARCH_KEY)
}

module.exports = {
  getHistory,
  findHistory,
  upsertHistory,
  updateProgress,
  removeHistory,
  clearHistory,
  pruneExpiredHistory,
  getFavorites,
  isFavorite,
  toggleFavorite,
  clearFavorites,
  getSearchHistory,
  addSearchHistory,
  clearSearchHistory
}
