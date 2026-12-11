App({
  globalData: {
    currentUser: null
  },

  onLaunch() {
    // 小程序启动时读取本地缓存的登录态，实现「下次打开仍然登录」
    try {
      const currentUser = wx.getStorageSync('current_user')
      if (currentUser && currentUser.account) {
        this.globalData.currentUser = currentUser
      }
    } catch (err) {
      // 缓存读取异常时降级为未登录状态，不阻塞启动
      console.error('[app] 读取登录态失败', err)
    }
  }
})
