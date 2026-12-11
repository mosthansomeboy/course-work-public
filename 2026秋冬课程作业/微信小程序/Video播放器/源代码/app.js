/**
 * 视界影院 - 视频播放器小程序
 * 入口文件：负责全局初始化、冷启动数据清理与全局状态维护
 */
const storage = require('./utils/storage')

App({
  globalData: {
    /** 最近一次进入播放页的影片，用于分享卡片兜底 */
    lastVideo: null,
    /** 系统信息，供页面自适应使用 */
    statusBarHeight: 20
  },

  onLaunch() {
    this.initSystemInfo()
    this.initLaunchRecord()
    // 每次冷启动清理过期观看历史（默认保留 30 天）
    storage.pruneExpiredHistory(30)
  },

  onError(err) {
    // 统一错误采集，便于定位线上问题
    console.error('[App onError]', err)
  },

  /** 读取窗口信息，计算状态栏高度 */
  initSystemInfo() {
    try {
      const info = wx.getWindowInfo ? wx.getWindowInfo() : wx.getSystemInfoSync()
      this.globalData.statusBarHeight = info.statusBarHeight || 20
    } catch (e) {
      this.globalData.statusBarHeight = 20
    }
  },

  /** 记录启动次数，用于"我的"页面展示使用天数 */
  initLaunchRecord() {
    const now = Date.now()
    const record = wx.getStorageSync('launch_record') || { count: 0, firstAt: now }
    record.count += 1
    record.lastAt = now
    wx.setStorageSync('launch_record', record)
  }
})
