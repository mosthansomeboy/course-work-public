// app.js
// 全局入口：负责采集一次设备信息，供自定义导航栏的页面复用
App({
  globalData: {
    statusBarHeight: 20,
    navHeight: 44,
    safeBottom: 0,
    // 简历数据缓存，避免页面重复构造
    resume: null
  },

  onLaunch() {
    this.measureDevice();
  },

  /**
   * 统计状态栏、胶囊按钮、底部安全区尺寸
   * 说明：自定义导航栏必须用胶囊按钮位置反推高度，不能写死 44px
   */
  measureDevice() {
    let winInfo = {};
    try {
      winInfo = wx.getWindowInfo ? wx.getWindowInfo() : wx.getSystemInfoSync();
    } catch (err) {
      console.warn('[app] 获取窗口信息失败', err);
    }

    const statusBarHeight = winInfo.statusBarHeight || 20;
    const screenHeight = winInfo.screenHeight || 812;
    const safeArea = winInfo.safeArea || { bottom: screenHeight };
    let navHeight = 44;

    try {
      const menu = wx.getMenuButtonBoundingClientRect();
      if (menu && menu.height) {
        // 胶囊上下留白相等 => 导航栏高度 = 上留白*2 + 胶囊高度
        navHeight = (menu.top - statusBarHeight) * 2 + menu.height;
      }
    } catch (err) {
      console.warn('[app] 胶囊按钮位置获取失败，回落为 44px', err);
    }

    Object.assign(this.globalData, {
      statusBarHeight,
      navHeight: Math.max(navHeight, 44),
      safeBottom: Math.max(screenHeight - safeArea.bottom, 0)
    });
  }
});
