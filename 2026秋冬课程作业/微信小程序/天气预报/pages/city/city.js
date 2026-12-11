/**
 * 城市管理：搜索、切换、添加、删除、定位
 */
const api = require('../../utils/api');
const util = require('../../utils/util');

const app = getApp();

/** 给城市补一个稳定的 key，避免 qid 为空时 wx:key 重复 */
function withId(c) {
  return {
    name: c.name,
    adm: c.adm || '',
    qid: c.qid || '',
    lat: c.lat,
    lon: c.lon,
    id: (c.qid || '') + '|' + c.name + '|' + c.lat + ',' + c.lon
  };
}

Page({
  data: {
    statusBarHeight: 20,
    keyword: '',
    cities: [],
    results: [],
    hot: []
  },

  onLoad: function () {
    this.setData({
      statusBarHeight: app.globalData.statusBarHeight,
      hot: api.CITY_POOL.slice(0, 9).map(withId)
    });
    this.syncCities();
  },

  /** 同步已添加城市（标记当前城市） */
  syncCities: function () {
    const current = app.globalData.city || {};
    const list = (app.globalData.cities || []).map(function (c) {
      const item = withId(c);
      item.active = (c.qid && c.qid === current.qid) || (!c.qid && c.name === current.name);
      return item;
    });
    this.setData({ cities: list });
  },

  /** 输入：300ms 防抖，避免频繁请求 */
  onInput: function (e) {
    const value = e.detail.value;
    this.setData({ keyword: value });
    if (this.timer) clearTimeout(this.timer);
    if (!value.trim()) {
      this.setData({ results: [] });
      return;
    }
    const that = this;
    this.timer = setTimeout(function () {
      that.doSearch(value);
    }, 300);
  },

  onConfirm: function (e) {
    this.doSearch(e.detail.value);
  },

  doSearch: function (keyword) {
    const that = this;
    api.searchCity(keyword).then(function (list) {
      that.setData({ results: list.map(withId) });
    }).catch(function () {
      util.toast('搜索失败，请稍后重试');
    });
  },

  clearKeyword: function () {
    this.setData({ keyword: '', results: [] });
  },

  /** 搜索结果的“添加” */
  pickCity: function (e) {
    const city = this.data.results[e.currentTarget.dataset.index];
    if (!city) return;
    this.applyCity(city);
  },

  /** 热门城市 */
  pickHot: function (e) {
    const city = this.data.hot[e.currentTarget.dataset.index];
    if (!city) return;
    this.applyCity(city);
  },

  /** 切换已添加城市 */
  selectCity: function (e) {
    const city = this.data.cities[e.currentTarget.dataset.index];
    if (!city) return;
    this.applyCity(city);
  },

  /** 设为当前城市并返回首页 */
  applyCity: function (city) {
    const target = {
      name: city.name,
      adm: city.adm || '',
      qid: city.qid || '',
      lat: city.lat,
      lon: city.lon
    };
    app.setCity(target);

    const cities = app.globalData.cities.slice();
    const exist = cities.some(function (c) {
      return (c.qid && c.qid === target.qid) || (!c.qid && c.name === target.name);
    });
    if (!exist) {
      cities.push(target);
      app.saveCities(cities);
    }

    app.globalData.needRefresh = true;
    this.syncCities();
    wx.navigateBack({ delta: 1 });
  },

  /** 删除城市 */
  deleteCity: function (e) {
    const index = e.currentTarget.dataset.index;
    const cities = app.globalData.cities.slice();
    cities.splice(index, 1);
    app.saveCities(cities);

    // 删除的是当前城市：自动切换到第一个
    if (this.data.cities[index] && this.data.cities[index].active) {
      app.setCity(cities[0]);
      app.globalData.needRefresh = true;
    }
    this.syncCities();
  },

  /** 定位当前城市 */
  locate: function () {
    const that = this;
    wx.getLocation({
      type: 'wgs84',
      success: function (res) {
        wx.showLoading({ title: '定位中', mask: true });
        api.cityByLocation(res.latitude, res.longitude).then(function (city) {
          wx.hideLoading();
          that.applyCity(city);
        }).catch(function () {
          wx.hideLoading();
          util.toast('定位失败，请手动搜索城市');
        });
      },
      fail: function () {
        wx.showModal({
          title: '需要定位权限',
          content: '开启定位后可自动显示所在城市的天气',
          confirmText: '去设置',
          success: function (r) {
            if (r.confirm) wx.openSetting();
          }
        });
      }
    });
  },

  goBack: function () {
    wx.navigateBack({ delta: 1 });
  }
});
