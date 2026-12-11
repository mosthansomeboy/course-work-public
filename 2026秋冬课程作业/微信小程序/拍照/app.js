/**
 * 随手拍 —— 全局逻辑
 * 负责照片的本地持久化：临时文件复制到用户目录，索引存入 Storage
 */
const STORAGE_KEY = 'shot_photos'
const fs = wx.getFileSystemManager()

App({
  globalData: {
    photos: []
  },

  /**
   * 读取照片索引列表（最新在前）
   * @returns {Array<{id: string, path: string, time: number}>}
   */
  getPhotos() {
    try {
      const list = wx.getStorageSync(STORAGE_KEY)
      return Array.isArray(list) ? list : []
    } catch (err) {
      console.error('[getPhotos] 读取失败', err)
      return []
    }
  },

  /**
   * 写入照片索引列表
   * @param {Array} list
   */
  savePhotos(list) {
    try {
      wx.setStorageSync(STORAGE_KEY, list)
    } catch (err) {
      console.error('[savePhotos] 写入失败', err)
    }
  },

  /**
   * 把相机产出的临时文件持久化，并写入索引
   * 临时路径（http://tmp/...）重启后会失效，必须复制到 USER_DATA_PATH 才能长期浏览
   * @param {string} tempFilePath 相机返回的临时路径
   * @returns {{id: string, path: string, time: number}}
   */
  addPhoto(tempFilePath) {
    if (!tempFilePath) {
      throw new Error('tempFilePath 不能为空')
    }

    const id = `${Date.now()}${Math.random().toString(36).slice(2, 8)}`
    const target = `${wx.env.USER_DATA_PATH}/shot_${id}.jpg`
    let savedPath = tempFilePath

    try {
      fs.copyFileSync(tempFilePath, target)
      savedPath = target
    } catch (err) {
      // 复制失败时退化为临时路径，本次会话内仍可浏览
      console.error('[addPhoto] 持久化失败，使用临时路径', err)
    }

    const record = { id, path: savedPath, time: Date.now() }
    const list = this.getPhotos()
    list.unshift(record)
    this.savePhotos(list)
    return record
  },

  /**
   * 删除单张照片（同时清理磁盘文件）
   * @param {string} id
   * @returns {Array} 删除后的列表
   */
  removePhoto(id) {
    const list = this.getPhotos()
    const target = list.find((item) => item.id === id)
    const rest = list.filter((item) => item.id !== id)
    this.savePhotos(rest)

    if (target) {
      this.unlink(target.path)
    }
    return rest
  },

  /**
   * 清空全部照片
   */
  clearPhotos() {
    this.getPhotos().forEach((item) => this.unlink(item.path))
    this.savePhotos([])
  },

  /**
   * 安全删除用户目录下的文件，忽略异常
   * @param {string} path
   */
  unlink(path) {
    if (!path || path.indexOf(wx.env.USER_DATA_PATH) !== 0) {
      return
    }
    try {
      fs.unlinkSync(path)
    } catch (err) {
      console.warn('[unlink] 文件已不存在或删除失败', path, err)
    }
  }
})
