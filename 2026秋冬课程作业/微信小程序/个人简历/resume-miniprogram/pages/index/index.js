// pages/index/index.js
const app = getApp();
const resume = require('../../utils/resume');

Page({
  data: {
    statusBarHeight: 20,
    navHeight: 44,
    safeBottom: 0,
    profile: resume.profile,
    stats: resume.stats,
    highlights: resume.highlights,
    shortcuts: resume.shortcuts,
    timeline: [],
    current: 0,
    navSolid: false
  },

  onLoad() {
    const { statusBarHeight, navHeight, safeBottom } = app.globalData;
    this.setData({
      statusBarHeight,
      navHeight,
      safeBottom,
      timeline: [
        {
          title: resume.internship.role + ' · 实习生',
          org: resume.internship.company,
          period: resume.internship.period,
          desc: resume.internship.points[0]
        },
        {
          title: resume.club.role + ' · ' + resume.club.org,
          org: resume.club.org,
          period: resume.club.period,
          desc: resume.club.points[2]
        }
      ]
    });
  },

  onShow() {
    // 返回首页时重置轮播状态，避免停留在失效的指示点
    this.setData({ current: 0 });
  },

  /** swiper 指示点变化 */
  handleSwiperChange(e) {
    this.setData({ current: e.detail.current });
  },

  /**
   * 页面滚动：超过一屏的 1/4 后浮出白色吸顶导航
   * 只在状态翻转时 setData，避免滚动过程中频繁通信
   */
  onPageScroll(e) {
    const solid = e.scrollTop > 180;
    if (solid !== this.data.navSolid) {
      this.setData({ navSolid: solid });
    }
  },

  /** 拨打电话：先校验号码，避免空号触发系统异常 */
  handleCall() {
    const phoneNumber = resume.profile.phone;
    if (!phoneNumber) {
      wx.showToast({ title: '暂无联系方式', icon: 'none' });
      return;
    }
    wx.makePhoneCall({
      phoneNumber,
      fail: () => wx.showToast({ title: '已取消拨号', icon: 'none' })
    });
  },

  /** 复制邮箱，附带震动反馈 */
  handleCopyEmail() {
    wx.setClipboardData({
      data: resume.profile.email,
      success: () => {
        wx.vibrateShort({ type: 'light' });
        wx.showToast({ title: '邮箱已复制', icon: 'success' });
      }
    });
  },

  goExperience() {
    wx.navigateTo({ url: '/pages/experience/experience?tab=1' });
  },

  onShareAppMessage() {
    return {
      title: `${resume.profile.name} · ${resume.profile.intent} | 个人简历`,
      path: '/pages/index/index'
    };
  },

  onShareTimeline() {
    return {
      title: `${resume.profile.name} · ${resume.profile.intent}`
    };
  }
});
