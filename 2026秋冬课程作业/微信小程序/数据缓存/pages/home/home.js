const storage = require('../../utils/storage')

Page({
  data: {
    currentAccount: '',
    avatarText: '?',
    cachedCount: 0,
    currentSize: 0,
    limitSize: 0
  },

  onShow() {
    const user = storage.getCurrentUser()
    if (!user) {
      // 没有登录态则回到登录页
      wx.reLaunch({ url: '/pages/login/login' })
      return
    }

    const info = storage.getStorageInfo()
    this.setData({
      currentAccount: user.account,
      avatarText: user.account.slice(0, 1).toUpperCase(),
      cachedCount: storage.getAccounts().length,
      currentSize: info.currentSize,
      limitSize: info.limitSize
    })
  },

  goAccounts() {
    wx.navigateTo({ url: '/pages/accounts/accounts' })
  },

  showRawData() {
    const info = storage.getStorageInfo()
    const dump = info.keys.map((key) => {
      const value = wx.getStorageSync(key)
      return `${key}: ${JSON.stringify(value)}`
    }).join('\n')

    wx.showModal({
      title: `缓存 key（${info.keys.length} 个）`,
      content: dump || '当前缓存为空',
      showCancel: false
    })
  },

  handleLogout() {
    wx.showModal({
      title: '退出登录',
      content: '仅清除登录态，本地保存的账号密码不会删除。',
      success: (res) => {
        if (!res.confirm) return
        storage.clearCurrentUser()
        getApp().globalData.currentUser = null
        wx.reLaunch({ url: '/pages/login/login' })
      }
    })
  }
})
