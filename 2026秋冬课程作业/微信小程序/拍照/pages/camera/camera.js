const app = getApp()

Page({
  data: {
    devicePosition: 'back',
    flash: 'off',
    shooting: false,
    cameraDenied: false,
    lastPhoto: '',
    photoCount: 0,
    statusBarHeight: 20
  },

  onLoad() {
    const info = wx.getWindowInfo ? wx.getWindowInfo() : wx.getSystemInfoSync()
    this.setData({ statusBarHeight: info.statusBarHeight || 20 })
    this.checkCameraAuth()
  },

  onShow() {
    const photos = app.getPhotos()
    this.setData({
      photoCount: photos.length,
      lastPhoto: photos.length ? photos[0].path : ''
    })
  },

  /**
   * 主动检查相机授权，避免用户只看到黑屏
   */
  checkCameraAuth() {
    wx.getSetting({
      success: (res) => {
        const status = res.authSetting['scope.camera']
        if (status === false) {
          this.setData({ cameraDenied: true })
        }
      },
      fail: (err) => console.warn('[checkCameraAuth] 查询授权失败', err)
    })
  },

  /**
   * 调用摄像头拍照（核心 API：CameraContext.takePhoto）
   */
  takePhoto() {
    if (this.data.shooting) {
      return
    }
    this.setData({ shooting: true })

    const ctx = wx.createCameraContext()
    ctx.takePhoto({
      quality: 'high',
      success: (res) => {
        try {
          const record = app.addPhoto(res.tempImagePath)
          this.setData({
            lastPhoto: record.path,
            photoCount: app.getPhotos().length,
            cameraDenied: false
          })
          wx.vibrateShort({ type: 'light' })
          wx.showToast({ title: '已保存', icon: 'success', duration: 700 })
        } catch (err) {
          console.error('[takePhoto] 保存失败', err)
          wx.showToast({ title: '保存失败', icon: 'none' })
        }
      },
      fail: (err) => {
        console.error('[takePhoto] 拍照失败', err)
        wx.showToast({ title: '拍照失败，请检查相机权限', icon: 'none' })
      },
      complete: () => {
        this.setData({ shooting: false })
      }
    })
  },

  toggleFlash() {
    this.setData({ flash: this.data.flash === 'off' ? 'on' : 'off' })
  },

  switchCamera() {
    this.setData({
      devicePosition: this.data.devicePosition === 'back' ? 'front' : 'back'
    })
  },

  onCameraError(e) {
    console.error('[camera] 组件异常', e.detail)
    this.setData({ cameraDenied: true })
  },

  openSetting() {
    wx.openSetting({
      success: (res) => {
        if (res.authSetting['scope.camera']) {
          this.setData({ cameraDenied: false })
        }
      }
    })
  },

  goAlbum() {
    wx.switchTab({ url: '/pages/album/album' })
  }
})
