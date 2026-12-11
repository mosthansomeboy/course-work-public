const videoApi = require('../../data/videos')
const storage = require('../../utils/storage')
const { formatCount, formatDuration } = require('../../utils/format')

const PAGE_SIZE = 4

Page({
  data: {
    banners: [],
    categories: videoApi.categories,
    activeCat: 'all',
    sectionTitle: '为你推荐',
    list: [],
    page: 0,
    hasMore: true,
    loading: false,
    total: 0,
    /** 继续观看（取最近一条未看完的记录） */
    continueWatching: null,
    /** 自定义导航栏需要避开状态栏 */
    statusBarHeight: 20
  },

  onLoad() {
    const app = getApp()
    this.setData({ statusBarHeight: (app && app.globalData.statusBarHeight) || 20 })
    this.initBanners()
    this.resetList()
  },

  onShow() {
    this.refreshContinueWatching()
  },

  /** 下拉刷新 */
  onPullDownRefresh() {
    this.initBanners()
    this.resetList()
    wx.stopPullDownRefresh()
    wx.showToast({ title: '已更新推荐', icon: 'none' })
  },

  /** 触底加载更多 */
  onReachBottom() {
    this.loadMore()
  },

  /** 轮播数据 */
  initBanners() {
    const banners = videoApi.getBanners().map((item) => ({
      id: item.id,
      title: item.title,
      subtitle: item.subtitle,
      cover: item.cover,
      badge: item.badge,
      durationText: formatDuration(item.duration)
    }))
    this.setData({ banners })
  },

  /** 取最近一条观看进度，用于"继续观看" */
  refreshContinueWatching() {
    const history = storage.getHistory()
    const target = history.find((item) => item.progress > 5 && item.duration - item.progress > 5)
    if (!target) {
      this.setData({ continueWatching: null })
      return
    }
    this.setData({
      continueWatching: {
        id: target.videoId,
        title: target.title,
        cover: target.cover,
        episodeIndex: target.episodeIndex,
        progressText: formatDuration(target.progress),
        percent: Math.min(100, Math.round((target.progress / (target.duration || 1)) * 100))
      }
    })
  },

  /** 重置列表并加载第一页 */
  resetList() {
    const all = videoApi.getByCategory(this.data.activeCat)
    this._pool = all
    this.setData({
      list: all.slice(0, PAGE_SIZE),
      page: 1,
      hasMore: all.length > PAGE_SIZE,
      total: all.length
    })
  },

  /** 加载下一页 */
  loadMore() {
    if (!this.data.hasMore || this.data.loading) return
    this.setData({ loading: true })
    // 模拟网络延迟，便于观察加载态
    setTimeout(() => {
      const nextPage = this.data.page + 1
      const pool = this._pool || []
      const nextList = pool.slice(0, nextPage * PAGE_SIZE)
      this.setData({
        list: nextList,
        page: nextPage,
        hasMore: nextList.length < pool.length,
        loading: false
      })
    }, 260)
  },

  /** 切换分类 */
  onCategoryTap(e) {
    const key = e.currentTarget.dataset.key
    if (key === this.data.activeCat) return
    const category = videoApi.categories.find((item) => item.key === key)
    this.setData({
      activeCat: key,
      sectionTitle: key === 'all' ? '为你推荐' : `${category ? category.name : ''}精选`,
      list: []
    })
    this.resetList()
    wx.pageScrollTo({ scrollTop: 0, duration: 200 })
  },

  /** 点击轮播图 */
  onBannerTap(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/play/play?id=${id}` })
  },

  /** 继续观看 */
  onContinueTap() {
    const item = this.data.continueWatching
    if (!item) return
    wx.navigateTo({
      url: `/pages/play/play?id=${item.id}&ep=${item.episodeIndex || 0}`
    })
  },

  /** 进入搜索页（tabBar 页面需用 switchTab） */
  goSearch() {
    wx.switchTab({ url: '/pages/search/search' })
  },

  /** 顶部榜单入口：滚动到列表并提示 */
  goRank() {
    wx.showToast({ title: '按评分排序中', icon: 'none' })
    const list = this.data.list.slice().sort((a, b) => b.score - a.score)
    this.setData({ list, sectionTitle: '高分榜单' })
  },

  onShareAppMessage() {
    return {
      title: '视界影院 · 好片随时看',
      path: '/pages/index/index'
    }
  }
})
