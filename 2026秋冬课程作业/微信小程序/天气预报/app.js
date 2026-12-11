/**
 * 小程序入口
 * 负责：状态栏高度计算、城市列表与数据源偏好的本地持久化
 */
const config = require('./utils/config');

App({
  globalData: {
    statusBarHeight: 20,
    navHeight: 64,
    city: null,        // 当前城市
    cities: [],        // 已添加城市
    source: 'auto',    // 数据源偏好：auto / qweather / baidu / demo
    needRefresh: false // 城市页切换后通知首页刷新
  },

  onLaunch: function () {
    // 1. 计算自定义导航栏高度，适配刘海屏
    let statusBarHeight = 20;
    let screenWidth = 375;
    try {
      const win = wx.getWindowInfo ? wx.getWindowInfo() : wx.getSystemInfoSync();
      statusBarHeight = win.statusBarHeight || 20;
      screenWidth = win.screenWidth || 375;
    } catch (e) {
      // 忽略：使用默认值
    }
    this.globalData.statusBarHeight = statusBarHeight;
    this.globalData.navHeight = statusBarHeight + 44;
    this.globalData.screenWidth = screenWidth;

    // 2. 读取本地城市与数据源设置
    const cities = wx.getStorageSync('cities') || [];
    const city = wx.getStorageSync('currentCity') || config.defaultCity;
    const source = wx.getStorageSync('source') || 'auto';

    if (!cities.length) {
      cities.push({
        name: config.defaultCity.name,
        adm: config.defaultCity.adm,
        qid: config.defaultCity.qid,
        lat: config.defaultCity.lat,
        lon: config.defaultCity.lon
      });
    }

    this.globalData.cities = cities;
    this.globalData.city = city;
    this.globalData.source = source;
  },

  /** 保存城市列表 */
  saveCities: function (cities) {
    this.globalData.cities = cities;
    wx.setStorageSync('cities', cities);
  },

  /** 切换当前城市 */
  setCity: function (city) {
    this.globalData.city = city;
    wx.setStorageSync('currentCity', city);
  },

  /** 设置数据源偏好 */
  setSource: function (source) {
    this.globalData.source = source;
    wx.setStorageSync('source', source);
  }
});
