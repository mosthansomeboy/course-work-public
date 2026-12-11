const storage = require('../../utils/storage')

/**
 * 把时间戳格式化为 yyyy-MM-dd HH:mm
 * @param {number} timestamp
 * @returns {string}
 */
function formatTime(timestamp) {
  if (!timestamp) return '-'
  const d = new Date(timestamp)
  const pad = (n) => (n < 10 ? '0' + n : '' + n)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

Page({
  data: {
    list: []
  },

  onShow() {
    this.refresh()
  },

  /** 从缓存读取列表并补充展示字段 */
  refresh() {
    const list = storage.getAccounts().map((item) => ({
      account: item.account,
      password: item.password,
      // 默认以掩码显示，点击「显示」后再渲染明文
      mask: '●'.repeat(Math.min(item.password.length, 12)),
      visible: false,
      updateText: formatTime(item.updateTime || item.createTime)
    }))
    this.setData({ list })
  },

  toggleVisible(e) {
    const index = Number(e.currentTarget.dataset.index)
    const key = `list[${index}].visible`
    this.setData({ [key]: !this.data.list[index].visible })
  },

  handleRemove(e) {
    const index = Number(e.currentTarget.dataset.index)
    const target = this.data.list[index]
    if (!target) return

    wx.showModal({
      title: '删除缓存',
      content: `确定删除账号「${target.account}」的本地记录？`,
      confirmColor: '#E03131',
      success: (res) => {
        if (!res.confirm) return
        storage.removeAccount(target.account)
        this.refresh()
        wx.showToast({ title: '已删除', icon: 'success' })
      }
    })
  },

  handleClearAll() {
    wx.showModal({
      title: '清空缓存',
      content: '将删除所有已保存的账号密码，操作不可恢复。',
      confirmColor: '#E03131',
      success: (res) => {
        if (!res.confirm) return
        // removeStorageSync 按 key 删除；clearStorageSync 会清空整个小程序缓存
        storage.clearAccounts()
        storage.clearRemember()
        this.refresh()
        wx.showToast({ title: '已清空', icon: 'success' })
      }
    })
  }
})
