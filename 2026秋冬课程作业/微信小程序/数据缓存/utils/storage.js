/**
 * 本地缓存读写封装
 * 统一使用同步接口（wx.setStorageSync 系列），便于在页面生命周期里直接取值。
 * 缓存 key 约定：
 *   account_list      Array<{account, password, createTime, updateTime}>
 *   remember_account  {account, password}   上次记住的登录信息
 *   current_user      {account, loginTime}  当前登录态
 */

const KEY_ACCOUNT_LIST = 'account_list'
const KEY_REMEMBER = 'remember_account'
const KEY_CURRENT_USER = 'current_user'

/**
 * 读取全部已缓存账号
 * @returns {Array<Object>} 账号列表，缓存不存在或格式异常时返回空数组
 */
function getAccounts() {
  try {
    const list = wx.getStorageSync(KEY_ACCOUNT_LIST)
    return Array.isArray(list) ? list : []
  } catch (err) {
    console.error('[storage] getAccounts 失败', err)
    return []
  }
}

/**
 * 写入账号列表（整体覆盖）
 * @param {Array<Object>} list
 */
function setAccounts(list) {
  try {
    wx.setStorageSync(KEY_ACCOUNT_LIST, list)
    return true
  } catch (err) {
    // 常见原因：超出单个 key 1MB / 整体 10MB 上限
    console.error('[storage] setAccounts 失败', err)
    return false
  }
}

/**
 * 按账号名查找单条记录
 * @param {string} account
 * @returns {Object|null}
 */
function findAccount(account) {
  const list = getAccounts()
  const target = list.find((item) => item.account === account)
  return target || null
}

/**
 * 新增或更新一条账号记录
 * @param {string} account 账号
 * @param {string} password 密码
 * @returns {{ok: boolean, isUpdate: boolean, message: string}}
 */
function saveAccount(account, password) {
  if (!account || !password) {
    return { ok: false, isUpdate: false, message: '账号和密码不能为空' }
  }

  const list = getAccounts()
  const index = list.findIndex((item) => item.account === account)
  const now = Date.now()

  if (index > -1) {
    list[index] = Object.assign({}, list[index], {
      password,
      updateTime: now
    })
  } else {
    list.unshift({
      account,
      password,
      createTime: now,
      updateTime: now
    })
  }

  const ok = setAccounts(list)
  return {
    ok,
    isUpdate: index > -1,
    message: ok ? (index > -1 ? '已更新本地记录' : '已保存到本地缓存') : '缓存写入失败'
  }
}

/**
 * 删除单个账号
 * @param {string} account
 */
function removeAccount(account) {
  const list = getAccounts().filter((item) => item.account !== account)
  return setAccounts(list)
}

/** 清空账号列表 */
function clearAccounts() {
  try {
    wx.removeStorageSync(KEY_ACCOUNT_LIST)
    return true
  } catch (err) {
    console.error('[storage] clearAccounts 失败', err)
    return false
  }
}

/**
 * 保存「记住账号密码」
 * @param {{account: string, password: string}} payload
 */
function saveRemember(payload) {
  try {
    wx.setStorageSync(KEY_REMEMBER, payload)
    return true
  } catch (err) {
    console.error('[storage] saveRemember 失败', err)
    return false
  }
}

/** 读取「记住账号密码」，没有则返回 null */
function getRememberedAccount() {
  try {
    const data = wx.getStorageSync(KEY_REMEMBER)
    return data && data.account ? data : null
  } catch (err) {
    console.error('[storage] getRememberedAccount 失败', err)
    return null
  }
}

/** 清除「记住账号密码」 */
function clearRemember() {
  try {
    wx.removeStorageSync(KEY_REMEMBER)
    return true
  } catch (err) {
    console.error('[storage] clearRemember 失败', err)
    return false
  }
}

/**
 * 写入当前登录态
 * @param {string} account
 */
function setCurrentUser(account) {
  try {
    wx.setStorageSync(KEY_CURRENT_USER, { account, loginTime: Date.now() })
    return true
  } catch (err) {
    console.error('[storage] setCurrentUser 失败', err)
    return false
  }
}

/** 读取当前登录态 */
function getCurrentUser() {
  try {
    const data = wx.getStorageSync(KEY_CURRENT_USER)
    return data && data.account ? data : null
  } catch (err) {
    console.error('[storage] getCurrentUser 失败', err)
    return null
  }
}

/** 退出登录：仅清除登录态，保留已存账号 */
function clearCurrentUser() {
  try {
    wx.removeStorageSync(KEY_CURRENT_USER)
    return true
  } catch (err) {
    console.error('[storage] clearCurrentUser 失败', err)
    return false
  }
}

/** 缓存占用信息，用于演示页展示 */
function getStorageInfo() {
  try {
    const info = wx.getStorageInfoSync()
    return {
      keys: info.keys || [],
      currentSize: info.currentSize || 0,
      limitSize: info.limitSize || 0
    }
  } catch (err) {
    console.error('[storage] getStorageInfo 失败', err)
    return { keys: [], currentSize: 0, limitSize: 0 }
  }
}

module.exports = {
  KEY_ACCOUNT_LIST,
  KEY_REMEMBER,
  KEY_CURRENT_USER,
  getAccounts,
  setAccounts,
  findAccount,
  saveAccount,
  removeAccount,
  clearAccounts,
  saveRemember,
  getRememberedAccount,
  clearRemember,
  setCurrentUser,
  getCurrentUser,
  clearCurrentUser,
  getStorageInfo
}
