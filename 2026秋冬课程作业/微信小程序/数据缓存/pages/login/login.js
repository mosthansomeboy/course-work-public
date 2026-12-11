const storage = require('../../utils/storage')

Page({
  data: {
    account: '',
    password: '',
    showPassword: false,
    remember: true,
    cachedCount: 0
  },

  onShow() {
    // 每次回到登录页都刷新缓存中的账号数量
    this.setData({ cachedCount: storage.getAccounts().length })
  },

  onLoad() {
    // 从缓存恢复上次记住的账号密码
    const remembered = storage.getRememberedAccount()
    if (remembered) {
      this.setData({
        account: remembered.account || '',
        password: remembered.password || '',
        remember: true
      })
    }
  },

  onAccountInput(e) {
    this.setData({ account: e.detail.value.trim() })
  },

  onPasswordInput(e) {
    this.setData({ password: e.detail.value })
  },

  togglePassword() {
    this.setData({ showPassword: !this.data.showPassword })
  },

  toggleRemember() {
    this.setData({ remember: !this.data.remember })
  },

  /**
   * 表单校验
   * @returns {boolean} 校验是否通过
   */
  validate() {
    const { account, password } = this.data
    if (!account) {
      wx.showToast({ title: '请输入账号', icon: 'none' })
      return false
    }
    if (account.length < 3) {
      wx.showToast({ title: '账号至少 3 个字符', icon: 'none' })
      return false
    }
    if (!password) {
      wx.showToast({ title: '请输入密码', icon: 'none' })
      return false
    }
    if (password.length < 6) {
      wx.showToast({ title: '密码至少 6 位', icon: 'none' })
      return false
    }
    return true
  },

  /**
   * 登录：与本地缓存的账号密码比对
   */
  handleLogin() {
    if (!this.validate()) return

    const { account, password, remember } = this.data
    const record = storage.findAccount(account)

    if (!record) {
      wx.showModal({
        title: '账号不存在',
        content: '本地缓存中没有该账号，是否立即注册？',
        confirmText: '去注册',
        success: (res) => {
          if (res.confirm) this.handleRegister()
        }
      })
      return
    }

    if (record.password !== password) {
      wx.showToast({ title: '密码错误', icon: 'none' })
      return
    }

    // 登录成功：写入登录态缓存
    storage.setCurrentUser(account)

    if (remember) {
      storage.saveRemember({ account, password })
    } else {
      storage.clearRemember()
    }

    wx.showToast({ title: '登录成功', icon: 'success', duration: 800 })
    setTimeout(() => {
      wx.reLaunch({ url: '/pages/home/home' })
    }, 800)
  },

  /**
   * 注册：把账号密码写入本地缓存
   */
  handleRegister() {
    if (!this.validate()) return

    const { account, password } = this.data
    const existed = storage.findAccount(account)

    const doSave = () => {
      const result = storage.saveAccount(account, password)
      if (!result.ok) {
        wx.showToast({ title: '保存失败，请重试', icon: 'none' })
        return
      }
      this.setData({ cachedCount: storage.getAccounts().length })
      wx.showToast({ title: result.message, icon: 'success' })
    }

    if (existed) {
      wx.showModal({
        title: '账号已存在',
        content: `账号「${account}」已在本地缓存中，是否覆盖登录密码？`,
        success: (res) => {
          if (res.confirm) doSave()
        }
      })
      return
    }

    doSave()
  },

  goAccounts() {
    wx.navigateTo({ url: '/pages/accounts/accounts' })
  }
})
