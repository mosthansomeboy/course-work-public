/**
 * 设置页：切换数据源、查看密钥状态、清理缓存
 */
const config = require('../../utils/config');
const util = require('../../utils/util');

const app = getApp();

Page({
  data: {
    statusBarHeight: 20,
    version: '1.2.0',
    sources: [],
    qweatherReady: false,
    baiduReady: false,
    cacheCount: 0
  },

  onLoad: function () {
    this.setData({ statusBarHeight: app.globalData.statusBarHeight });
    this.syncSources();
    this.syncKeys();
    this.countCache();
  },

  onShow: function () {
    this.syncSources();
  },

  /** 数据源选项 */
  syncSources: function () {
    const current = app.globalData.source || 'auto';
    const list = [
      { key: 'auto', name: '自动（推荐）', desc: '配置密钥时优先和风/百度，未配置时使用 Open-Meteo 真实数据' },
      { key: 'qweather', name: '和风天气', desc: '7 天 + 24 小时 + 空气质量 + 生活指数，需配置 KEY' },
      { key: 'baidu', name: '百度天气', desc: '实时天气 + 7 天预报 + 生活指数，需配置 AK' },
      { key: 'openmeteo', name: 'Open-Meteo（免密钥）', desc: '真实气象数据，不需申请密钥，逐小时与 7 天预报' },
      { key: 'demo', name: '演示数据', desc: '不请求网络，按城市气候生成，用于课堂演示与联调' }
    ].map(function (it) {
      it.active = it.key === current;
      return it;
    });
    this.setData({ sources: list });
  },

  syncKeys: function () {
    this.setData({
      qweatherReady: !!config.qweather.key,
      baiduReady: !!config.baidu.ak
    });
  },

  countCache: function () {
    let n = 0;
    try {
      const info = wx.getStorageInfoSync();
      n = (info.keys || []).filter(function (k) { return k.indexOf('weather_') === 0; }).length;
    } catch (e) {
      n = 0;
    }
    this.setData({ cacheCount: n });
  },

  switchSource: function (e) {
    const key = e.currentTarget.dataset.key;
    app.setSource(key);
    app.globalData.needRefresh = true;
    this.syncSources();
    util.toast('已切换为：' + ({ auto: '自动', qweather: '和风天气', baidu: '百度天气', openmeteo: 'Open-Meteo', demo: '演示数据' }[key] || key));
  },

  clearCache: function () {
    try {
      const info = wx.getStorageInfoSync();
      (info.keys || []).forEach(function (k) {
        if (k.indexOf('weather_') === 0) wx.removeStorageSync(k);
      });
      util.toast('缓存已清除');
    } catch (e) {
      util.toast('清除失败');
    }
    this.countCache();
  },

  goBack: function () {
    wx.navigateBack({ delta: 1 });
  }
});
