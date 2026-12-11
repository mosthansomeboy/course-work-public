const storage = require('../../utils/storage')
const fmt = require('../../utils/format')

Page({
  data: {
    tab: 'history',
    history: [],
    favorites: [],
    emptyText: '',
    emptySub: ''
  },

  onLoad(options) {
    if (options && options.tab === 'favorite') {
      this.setData({ tab: 'favorite' })
    }
  },

  onShow() {
    this.reload()
  },

  /** 重新读取本地数据并格式化 */
  reload() {
    const history = storage.getHistory().map((item) => {
      const percent = item.duration ? Math.min(100, Math.round((item.progress / item.duration) * 100)) : 0
      return {
        videoId: item.videoId,
        title: item.title,
        cover: item.cover,
        episodeIndex: item.episodeIndex || 0,
        percent,
        progressText: fmt.formatDuration(item.progress),
        durationText: fmt.formatDuration(item.duration),
        timeText: fmt.formatRelative(item.updatedAt)
      }
    })

    const favorites = storage.getFavorites().map((item) => ({
      videoId: item.videoId,
      title: item.title,
      cover: item.cover,
      score: Number(item.score || 0).toFixed(1),
      tagText: (item.tags && item.tags[0]) || '',
      timeText: fmt.formatRelative(item.createdAt)
    }))

    this.setData({
      history,
      favorites,
      emptyText: this.data.tab === 'history' ? '还没有观看记录' : '还没有收藏任何影片',
      emptySub: this.data.tab === 'history' ? '去首页挑一部开始看吧' : '在播放页点击收藏即可加入'
    })
  },

  switchTab(e) {
    const tab = e.currentTarget.dataset.tab
    if (tab === this.data.tab) return
    this.setData({
      tab,
      emptyText: tab === 'history' ? '还没有观看记录' : '还没有收藏任何影片',
      emptySub: tab === 'history' ? '去首页挑一部开始看吧' : '在播放页点击收藏即可加入'
    })
  },

  /** 打开播放页（历史记录会带上集数，便于续播） */
  onItemTap(e) {
    const { id, ep } = e.currentTarget.dataset
    wx.navigateTo({ url: `/pages/play/play?id=${id}&ep=${ep || 0}` })
  },

  /** 删除单条 */
  onDelete(e) {
    const { id, type } = e.currentTarget.dataset
    wx.showModal({
      title: '确认删除',
      content: type === 'history' ? '删除后该影片的观看进度也会一并清除' : '确定要取消收藏吗',
      confirmColor: '#FF5C7A',
      success: (res) => {
        if (!res.confirm) return
        if (type === 'history') {
          storage.removeHistory(id)
        } else {
          const target = this.data.favorites.find((item) => item.videoId === id)
          storage.toggleFavorite({ id: target.videoId })
        }
        this.reload()
        wx.showToast({ title: '已删除', icon: 'none' })
      }
    })
  },

  /** 清空当前列表 */
  onClearAll() {
    const isHistory = this.data.tab === 'history'
    if (!(isHistory ? this.data.history.length : this.data.favorites.length)) return
    wx.showModal({
      title: isHistory ? '清空观看历史' : '清空收藏',
      content: '该操作不可恢复，确定继续吗',
      confirmColor: '#FF5C7A',
      success: (res) => {
        if (!res.confirm) return
        if (isHistory) {
          storage.clearHistory()
        } else {
          storage.clearFavorites()
        }
        this.reload()
        wx.showToast({ title: '已清空', icon: 'none' })
      }
    })
  },

  goHome() {
    wx.switchTab({ url: '/pages/index/index' })
  }
})
