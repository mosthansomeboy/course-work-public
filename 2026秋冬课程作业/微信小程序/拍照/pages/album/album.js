const app = getApp()

Page({
  data: {
    photos: []
  },

  onShow() {
    this.refresh()
  },

  /**
   * 从缓存读取照片并补充展示用时间文案
   */
  refresh() {
    const photos = app.getPhotos().map((item, index) => ({
      ...item,
      timeText: formatTime(item.time, index)
    }))
    this.setData({ photos })
  },

  /**
   * 浏览照片：全屏预览，左右滑动切换（核心 API：wx.previewImage）
   */
  preview(e) {
    const index = e.currentTarget.dataset.index
    const urls = this.data.photos.map((item) => item.path)
    wx.previewImage({
      current: urls[index],
      urls,
      fail: (err) => {
        console.error('[preview] 预览失败', err)
        wx.showToast({ title: '预览失败', icon: 'none' })
      }
    })
  },

  /**
   * 长按照片：删除
   */
  onLongPress(e) {
    const index = e.currentTarget.dataset.index
    const photo = this.data.photos[index]
    if (!photo) {
      return
    }

    wx.showActionSheet({
      itemList: ['删除这张照片'],
      itemColor: '#e5484d',
      success: (res) => {
        if (res.tapIndex === 0) {
          app.removePhoto(photo.id)
          this.refresh()
          wx.showToast({ title: '已删除', icon: 'none' })
        }
      },
      fail: () => {}
    })
  },

  /**
   * 清空全部照片
   */
  clearAll() {
    if (!this.data.photos.length) {
      return
    }
    wx.showModal({
      title: '清空照片墙',
      content: `将删除全部 ${this.data.photos.length} 张照片，且不可恢复`,
      confirmText: '清空',
      confirmColor: '#e5484d',
      success: (res) => {
        if (res.confirm) {
          app.clearPhotos()
          this.refresh()
        }
      }
    })
  },

  goCamera() {
    wx.switchTab({ url: '/pages/camera/camera' })
  }
})

/**
 * 把时间戳格式化成「今天 17:08」「昨天 09:30」「12-08 20:11」
 * @param {number} timestamp
 * @param {number} index 列表序号，第 0 张显示为「刚刚」
 * @returns {string}
 */
function formatTime(timestamp, index) {
  if (!timestamp) {
    return ''
  }

  const date = new Date(timestamp)
  const now = new Date()
  const pad = (n) => (n < 10 ? `0${n}` : `${n}`)
  const clock = `${pad(date.getHours())}:${pad(date.getMinutes())}`

  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime()
  const startOfThatDay = new Date(date.getFullYear(), date.getMonth(), date.getDate()).getTime()
  const diffDay = Math.round((startOfToday - startOfThatDay) / 86400000)

  if (index === 0 && Date.now() - timestamp < 60 * 1000) {
    return '刚刚'
  }
  if (diffDay === 0) {
    return `今天 ${clock}`
  }
  if (diffDay === 1) {
    return `昨天 ${clock}`
  }
  return `${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${clock}`
}
