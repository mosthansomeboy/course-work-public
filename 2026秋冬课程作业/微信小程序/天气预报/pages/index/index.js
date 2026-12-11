/**
 * 首页：展示当前城市天气
 * 数据流：本地缓存 -> 接口（和风 / 百度）-> 演示数据兜底
 */
const api = require('../../utils/api');
const util = require('../../utils/util');
const weather = require('../../utils/weather');
const viewmodel = require('../../utils/viewmodel');

const app = getApp();

Page({
  data: {
    statusBarHeight: 20,
    bg: weather.gradientOf('sunny', false),
    city: { name: '郑州', adm: '河南' },
    loading: true,
    refreshing: false,
    sourceLabel: '—',
    updateText: '',
    high: '--',
    low: '--',
    tipText: '',
    now: { temp: '--', text: '', feelsLike: '--', icon: '/assets/icons/partly.png' },
    hourly: [],
    daily: [],
    indices: [],
    metrics: [],
    sun: { show: false },
    alert: { show: false, text: '' },
    hasAqi: false,
    aqi: { value: '--', category: '--', color: '#9AA6B5', percent: 0, sub: '', time: '', detail: [], hasDetail: false }
  },

  onLoad: function () {
    this.setData({ statusBarHeight: app.globalData.statusBarHeight });
    // 先显示缓存城市名，避免白屏
    const city = app.globalData.city;
    this.setData({ city: { name: city.name, adm: city.adm || '' } });
    this.loadWeather(false);
  },

  onShow: function () {
    // 从城市页返回时刷新
    if (app.globalData.needRefresh) {
      app.globalData.needRefresh = false;
      const city = app.globalData.city;
      this.setData({ city: { name: city.name, adm: city.adm || '' } });
      this.loadWeather(true);
    }
  },

  onPullDownRefresh: function () {
    this.loadWeather(true).then(function () {
      wx.stopPullDownRefresh();
    });
  },

  /** 拉取天气数据 */
  loadWeather: function (force) {
    const that = this;
    this.setData({ refreshing: true });
    return api.getWeather(app.globalData.city, {
      force: force,
      source: app.globalData.source
    }).then(function (data) {
      that.setData(viewmodel.build(data));
    }).catch(function (err) {
      console.error('[index] 加载天气失败', err);
      util.toast('天气加载失败，请稍后重试');
    }).then(function () {
      that.setData({ refreshing: false, loading: false });
    });
  },

  /** 点击生活指数查看详情 */
  showIndex: function (e) {
    const item = this.data.indices[e.currentTarget.dataset.index];
    if (!item) return;
    wx.showModal({
      title: item.name + '指数 · ' + item.category,
      content: item.text,
      showCancel: false,
      confirmText: '知道了',
      confirmColor: '#4C86C6'
    });
  },

  goCity: function () {
    wx.navigateTo({ url: '/pages/city/city' });
  },

  goAbout: function () {
    wx.navigateTo({ url: '/pages/about/about' });
  },

  refresh: function () {
    if (this.data.refreshing) return;
    util.toast('正在刷新');
    this.loadWeather(true);
  }
});
