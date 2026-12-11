const videoApi = require('../../data/videos')
const storage = require('../../utils/storage')

Page({
  data: {
    keyword: '',
    searched: false,
    results: [],
    history: [],
    hotWords: ['星际回响', '纪录片', '动漫', '深海之下', '美食', '科幻']
  },

  onShow() {
    this.setData({ history: storage.getSearchHistory() })
  },

  /** 输入时实时联想（防抖） */
  onInput(e) {
    const keyword = e.detail.value
    this.setData({ keyword })
    if (!keyword) {
      this.setData({ searched: false, results: [] })
    }
  },

  /** 点击键盘"搜索" */
  onConfirm() {
    this.doSearch(this.data.keyword)
  },

  /** 点击热词 / 历史词 */
  onChipTap(e) {
    const keyword = e.currentTarget.dataset.k
    this.setData({ keyword })
    this.doSearch(keyword)
  },

  /** 执行搜索 */
  doSearch(keyword) {
    const key = String(keyword || '').trim()
    if (!key) {
      wx.showToast({ title: '请输入关键词', icon: 'none' })
      return
    }
    const results = videoApi.search(key)
    this.setData({ searched: true, results, keyword: key })
    storage.addSearchHistory(key)
    this.setData({ history: storage.getSearchHistory() })
    wx.hideKeyboard()
  },

  /** 清空输入 */
  onClearInput() {
    this.setData({ keyword: '', searched: false, results: [] })
  },

  /** 清空搜索历史 */
  clearHistory() {
    storage.clearSearchHistory()
    this.setData({ history: [] })
    wx.showToast({ title: '已清空搜索历史', icon: 'none' })
  },

  /** 空结果时回到推荐 */
  goHome() {
    wx.switchTab({ url: '/pages/index/index' })
  }
})
