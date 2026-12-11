const storage = require('../../utils/storage')

const VERSION = '1.0.0'

Page({
  data: {
    favCount: 0,
    historyCount: 0,
    watchMinutes: 0,
    days: 1,
    cacheSize: '0 KB',
    version: VERSION
  },

  onShow() {
    this.refresh()
  },

  refresh() {
    const history = storage.getHistory()
    const favorites = storage.getFavorites()
    const totalSeconds = history.reduce((sum, item) => sum + (item.progress || 0), 0)
    const record = wx.getStorageSync('launch_record') || {}
    const days = record.firstAt ? Math.max(1, Math.ceil((Date.now() - record.firstAt) / 86400000)) : 1

    this.setData({
      favCount: favorites.length,
      historyCount: history.length,
      watchMinutes: Math.round(totalSeconds / 60),
      days
    })

    wx.getStorageInfo({
      success: (res) => {
        this.setData({ cacheSize: `${res.currentSize} KB` })
      }
    })
  },

  goFavorites() {
    wx.navigateTo({ url: '/pages/library/library?tab=favorite' })
  },

  goHistory() {
    wx.navigateTo({ url: '/pages/library/library?tab=history' })
  },

  /** 清除本地数据 */
  clearCache() {
    wx.showModal({
      title: '清除缓存',
      content: '将清除观看历史、收藏与搜索记录，且无法恢复',
      confirmColor: '#FF5C7A',
      success: (res) => {
        if (!res.confirm) return
        wx.clearStorageSync()
        wx.setStorageSync('launch_record', { count: 0, firstAt: Date.now(), lastAt: Date.now() })
        this.refresh()
        wx.showToast({ title: '已清除', icon: 'none' })
      }
    })
  },

  about() {
    wx.showModal({
      title: '关于视界影院',
      content:
        '视界影院 v' +
        VERSION +
        '\n一个基于微信小程序原生框架实现的视频播放器，支持分类浏览、搜索、倍速与清晰度切换、播放进度记忆、观看历史与收藏。\n\n内容仅用于课程演示。',
      showCancel: false,
      confirmText: '知道了'
    })
  },

  feedback() {
    wx.showModal({
      title: '意见反馈',
      content: '如有问题或建议，可通过课程群联系作者，或在项目仓库提交 Issue。',
      showCancel: false,
      confirmText: '好的'
    })
  },

  onShareAppMessage() {
    return {
      title: '视界影院 · 好片随时看',
      path: '/pages/index/index'
    }
  }
})
