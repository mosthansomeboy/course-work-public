// pages/experience/experience.js
const resume = require('../../utils/resume');

const TAB_KEYS = ['education', 'internship', 'club', 'cert'];

Page({
  data: {
    tabs: [
      { key: 'education', label: '教育' },
      { key: 'internship', label: '实习' },
      { key: 'club', label: '社团' },
      { key: 'cert', label: '证书' }
    ],
    active: 0,
    name: resume.profile.name,
    education: resume.education,
    internship: resume.internship,
    club: resume.club,
    certificates: resume.certificates,
    toolkit: resume.toolkit.slice(0, 4),
    // 排名进度：前 20% 折算为"优于 80% 的同学"
    rankPercent: 80
  },

  onLoad(options) {
    const tab = Number(options.tab);
    if (!Number.isNaN(tab) && tab >= 0 && tab < TAB_KEYS.length) {
      this.setData({ active: tab });
    }
  },

  handleTabTap(e) {
    const index = Number(e.currentTarget.dataset.index);
    if (index === this.data.active) return;
    wx.vibrateShort({ type: 'light' });
    this.setData({ active: index });
  },

  /** 证书卡片点击：展示证书说明 */
  handleCertTap(e) {
    const cert = this.data.certificates[e.currentTarget.dataset.index];
    if (!cert) return;
    wx.showModal({
      title: cert.name,
      content: `${cert.code}｜${cert.desc}`,
      showCancel: false,
      confirmText: '知道了'
    });
  },

  handleCopyEmail() {
    wx.setClipboardData({
      data: resume.profile.email,
      success: () => wx.showToast({ title: '邮箱已复制', icon: 'success' })
    });
  },

  onShareAppMessage() {
    return {
      title: `${resume.profile.name} · 教育 / 实习 / 社团经历`,
      path: '/pages/experience/experience'
    };
  }
});
