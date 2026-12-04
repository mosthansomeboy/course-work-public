// pages/contact/contact.js
const resume = require('../../utils/resume');

Page({
  data: {
    profile: resume.profile,
    cities: ['北京', '上海', '深圳', '杭州'],
    cityIndex: 0,
    jobTypes: [
      { value: 'intern', label: '实习' },
      { value: 'campus', label: '校招' },
      { value: 'social', label: '社招' }
    ],
    jobType: 'intern',
    focuses: [
      { name: '渗透测试', on: true },
      { name: '安全运维', on: false },
      { name: '应急响应', on: false }
    ],
    salary: 11,
    acceptTravel: false,
    agree: false,
    name: '',
    contact: ''
  },

  onLoad() {
    // 城市默认取简历中的期望城市
    const idx = this.data.cities.indexOf(resume.profile.city);
    if (idx >= 0) this.setData({ cityIndex: idx });
  },

  handleCityChange(e) {
    this.setData({ cityIndex: Number(e.detail.value) });
  },

  handleJobTypeChange(e) {
    this.setData({ jobType: e.detail.value });
  },

  /**
   * checkbox-group 的 value 是"已勾选项的 value 数组"
   * 这里回写到 focuses，保证视图与数据同源
   */
  handleFocusChange(e) {
    const chosen = e.detail.value || [];
    const focuses = this.data.focuses.map((item) => ({
      name: item.name,
      on: chosen.indexOf(item.name) > -1
    }));
    this.setData({ focuses });
  },

  handleSalaryChange(e) {
    this.setData({ salary: e.detail.value });
  },

  handleTravelChange(e) {
    this.setData({ acceptTravel: e.detail.value });
  },

  handleAgreeChange(e) {
    this.setData({ agree: e.detail.value });
  },

  handleCall() {
    wx.makePhoneCall({ phoneNumber: this.data.profile.phone });
  },

  handleCopy(e) {
    const type = e.currentTarget.dataset.type;
    const value = type === 'phone' ? this.data.profile.phone : this.data.profile.email;
    wx.setClipboardData({
      data: value,
      success: () => wx.showToast({ title: '已复制', icon: 'success' })
    });
  },

  /**
   * 表单提交：前端只做基础校验，真实项目应提交到后端接口
   * 校验项：称呼、联系方式（手机或邮箱）、知情同意
   */
  handleSubmit(e) {
    const form = e.detail.value || {};
    const name = (form.name || '').trim();
    const contact = (form.contact || '').trim();
    const isPhone = /^1[3-9]\d{9}$/.test(contact);
    const isMail = /^\S+@\S+\.\S+$/.test(contact);

    if (!name) {
      wx.showToast({ title: '请填写称呼', icon: 'none' });
      return;
    }
    if (!isPhone && !isMail) {
      wx.showToast({ title: '请填写正确的手机号或邮箱', icon: 'none' });
      return;
    }
    if (!this.data.agree) {
      wx.showToast({ title: '请先同意信息使用说明', icon: 'none' });
      return;
    }

    // 真实项目此处调用 wx.request 提交，这里以本地存储模拟投递记录
    const record = {
      name,
      contact,
      city: this.data.cities[this.data.cityIndex],
      jobType: this.data.jobType,
      focus: this.data.focuses.filter((item) => item.on).map((item) => item.name),
      salary: this.data.salary,
      acceptTravel: this.data.acceptTravel,
      message: form.message || '',
      createdAt: Date.now()
    };
    const list = wx.getStorageSync('applyRecords') || [];
    list.unshift(record);
    wx.setStorageSync('applyRecords', list.slice(0, 20));

    wx.showModal({
      title: '意向已记录',
      content: '感谢关注，我会在 24 小时内通过预留联系方式与您沟通。',
      showCancel: false,
      confirmText: '好的',
      success: () => this.setData({ name: '', contact: '', agree: false })
    });
  },

  onShareAppMessage() {
    return {
      title: `联系 ${resume.profile.name} · ${resume.profile.intent}`,
      path: '/pages/contact/contact'
    };
  }
});
