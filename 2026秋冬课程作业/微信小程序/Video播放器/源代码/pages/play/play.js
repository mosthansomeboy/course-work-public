const videoApi = require('../../data/videos')
const storage = require('../../utils/storage')
const fmt = require('../../utils/format')

const RATES = ['0.75', '1.0', '1.25', '1.5', '2.0']
const QUALITY_LABELS = ['高清 1080P', '标清 480P']
const SAVE_INTERVAL = 5000

Page({
  data: {
    video: null,
    episodeIndex: 0,
    episode: null,

    /* 播放器状态 */
    src: '',
    poster: '',
    autoplay: true,
    initialTime: 0,
    playing: false,
    currentTime: 0,
    duration: 0,
    percent: 0,
    currentText: '00:00',
    durationText: '00:00',
    videoDurationCN: '',
    rateText: '1.0x',
    qualityText: '高清',

    /* 交互状态 */
    descExpanded: false,
    isFav: false,
    liked: false,
    likeText: '0',
    viewsText: '0',
    resumeTip: '',

    related: []
  },

  onLoad(options) {
    const video = videoApi.getById(options.id)
    if (!video) {
      wx.showToast({ title: '影片不存在', icon: 'none' })
      setTimeout(() => wx.navigateBack(), 800)
      return
    }

    const episodeIndex = fmt.clamp(Number(options.ep) || 0, 0, video.episodes.length - 1)
    const history = storage.findHistory(video.id)
    const canResume =
      history && history.progress > 5 && history.duration && history.duration - history.progress > 5

    wx.setNavigationBarTitle({ title: video.title })

    this.setData({
      video,
      episodeIndex,
      episode: video.episodes[episodeIndex],
      src: video.episodes[episodeIndex].url,
      poster: video.cover,
      initialTime: canResume ? history.progress : 0,
      duration: video.duration,
      durationText: fmt.formatDuration(video.duration),
      videoDurationCN: fmt.formatDurationCN(video.duration),
      viewsText: fmt.formatCount(video.views),
      isFav: storage.isFavorite(video.id),
      liked: !!wx.getStorageSync('like_' + video.id),
      likeText: fmt.formatCount(video.likes + (wx.getStorageSync('like_' + video.id) ? 1 : 0)),
      resumeTip: canResume ? `已为你续播上次进度 ${fmt.formatDuration(history.progress)}` : '',
      related: videoApi.getRelated(video, 4).map((item) => ({
        id: item.id,
        title: item.title,
        cover: item.cover,
        score: Number(item.score).toFixed(1),
        durationText: fmt.formatDurationCN(item.duration)
      }))
    })

    // 记录一次观看（点击即视为已观看，进度随后由 timeupdate 更新）
    storage.upsertHistory({
      videoId: video.id,
      title: video.title,
      cover: video.cover,
      episodeIndex,
      episodeTitle: video.episodes[episodeIndex].title,
      progress: canResume ? history.progress : 0,
      duration: video.duration
    })

    if (canResume) {
      wx.showToast({ title: '已续播上次进度', icon: 'none' })
    }
  },

  onShow() {
    // 从其它页面返回时同步收藏状态
    if (this.data.video) {
      this.setData({ isFav: storage.isFavorite(this.data.video.id) })
    }
  },

  onUnload() {
    this.saveProgress(true)
  },

  onHide() {
    this.saveProgress(true)
  },

  /* ------------------------- 播放器事件 ------------------------- */

  getVideoContext() {
    if (!this._ctx) {
      this._ctx = wx.createVideoContext('player', this)
    }
    return this._ctx
  },

  onPlay() {
    this.setData({ playing: true })
  },

  onPause() {
    this.setData({ playing: false })
    this.saveProgress(true)
  },

  /** 时间更新：驱动进度条 + 节流写入播放进度 */
  onTimeUpdate(e) {
    const { currentTime, duration } = e.detail
    const total = duration || this.data.duration || 0
    const percent = total ? Math.min(100, (currentTime / total) * 100) : 0
    this.setData({
      currentTime,
      duration: total,
      percent,
      currentText: fmt.formatDuration(currentTime),
      durationText: fmt.formatDuration(total)
    })
    const now = Date.now()
    if (!this._lastSave || now - this._lastSave > SAVE_INTERVAL) {
      this._lastSave = now
      storage.updateProgress(this.data.video.id, currentTime, total)
    }
  },

  /** 元数据加载完成：处理切换清晰度后的定位 */
  onLoadedMetadata() {
    if (this._pendingSeek && this._pendingSeek > 0) {
      const seekTarget = this._pendingSeek
      this._pendingSeek = 0
      this.getVideoContext().seek(seekTarget)
    }
  },

  /** 播放结束：自动连播下一集 */
  onEnded() {
    const { video, episodeIndex } = this.data
    storage.updateProgress(video.id, video.duration, video.duration)
    const next = episodeIndex + 1
    if (next < video.episodes.length) {
      wx.showToast({ title: `即将播放第 ${next + 1} 集`, icon: 'none' })
      setTimeout(() => this.switchEpisode(next), 600)
    } else {
      this.setData({ playing: false })
      wx.showToast({ title: '已播放完毕', icon: 'none' })
    }
  },

  /** 播放出错：自动切换备用线路 */
  onError(e) {
    console.warn('[video error]', e.detail)
    const { episode } = this.data
    if (episode && episode.backup && !this._usingBackup) {
      this._usingBackup = true
      this._pendingSeek = this.data.currentTime
      this.setData({ src: episode.backup })
      wx.showToast({ title: '主线路异常，已切换备用线路', icon: 'none' })
      return
    }
    wx.showModal({
      title: '播放失败',
      content: '当前视频源无法访问，请检查网络或在小程序后台配置合法域名',
      showCancel: false
    })
  },

  onWaiting() {
    wx.showLoading({ title: '缓冲中', mask: false })
  },

  onProgressUpdate() {
    wx.hideLoading()
  },

  /** 点击画面：播放 / 暂停 */
  onTapVideo() {
    this.togglePlay()
  },

  togglePlay() {
    const ctx = this.getVideoContext()
    if (this.data.playing) {
      ctx.pause()
    } else {
      ctx.play()
    }
  },

  /** 拖动进度条 */
  onSeek(e) {
    const value = e.detail.value
    const total = this.data.duration || 0
    this.getVideoContext().seek((value / 100) * total)
    this.setData({ percent: value })
  },

  /** 切换倍速 */
  onRateTap() {
    wx.showActionSheet({
      itemList: RATES.map((rate) => `${rate}x`),
      success: (res) => {
        const rate = Number(RATES[res.tapIndex])
        this.getVideoContext().playbackRate(rate)
        this.setData({ rateText: `${RATES[res.tapIndex]}x` })
        wx.showToast({ title: `已切换 ${RATES[res.tapIndex]}x`, icon: 'none' })
      }
    })
  },

  /** 切换清晰度：保留当前播放进度 */
  onQualityTap() {
    wx.showActionSheet({
      itemList: QUALITY_LABELS,
      success: (res) => {
        if (res.tapIndex === this.data.qualityIndex) return
        const { episode, currentTime } = this.data
        // 演示数据：高清走主线路，标清走备用线路
        const nextSrc = res.tapIndex === 0 ? episode.url : episode.backup || episode.url
        this._usingBackup = res.tapIndex !== 0
        this._pendingSeek = currentTime
        this.setData({
          qualityIndex: res.tapIndex,
          qualityText: res.tapIndex === 0 ? '高清' : '标清',
          src: nextSrc,
          autoplay: true
        })
        wx.showToast({ title: `已切换${QUALITY_LABELS[res.tapIndex]}`, icon: 'none' })
      }
    })
  },

  /** 全屏 */
  onFullscreen() {
    this.getVideoContext().requestFullscreen({ direction: 90 })
  },

  /* ------------------------- 选集 ------------------------- */

  onEpisodeTap(e) {
    const index = Number(e.currentTarget.dataset.index)
    if (index === this.data.episodeIndex) return
    this.switchEpisode(index)
  },

  switchEpisode(index) {
    const { video } = this.data
    const episode = video.episodes[index]
    this._usingBackup = false
    this._pendingSeek = 0
    this.setData({
      episodeIndex: index,
      episode,
      src: episode.url,
      autoplay: true,
      initialTime: 0,
      currentTime: 0,
      percent: 0,
      currentText: '00:00'
    })
    storage.upsertHistory({
      videoId: video.id,
      title: video.title,
      cover: video.cover,
      episodeIndex: index,
      episodeTitle: episode.title,
      progress: 0,
      duration: video.duration
    })
    wx.pageScrollTo({ scrollTop: 0, duration: 200 })
  },

  /* ------------------------- 交互 ------------------------- */

  toggleDesc() {
    this.setData({ descExpanded: !this.data.descExpanded })
  },

  toggleFav() {
    const { video } = this.data
    const added = storage.toggleFavorite(video)
    this.setData({ isFav: added })
    wx.showToast({ title: added ? '已加入收藏' : '已取消收藏', icon: 'none' })
  },

  toggleLike() {
    const { video, liked } = this.data
    const next = !liked
    wx.setStorageSync('like_' + video.id, next)
    this.setData({
      liked: next,
      likeText: fmt.formatCount(video.likes + (next ? 1 : 0))
    })
    wx.vibrateShort({ type: 'light' })
  },

  onRelatedTap(e) {
    const id = e.currentTarget.dataset.id
    if (id === this.data.video.id) return
    wx.redirectTo({ url: `/pages/play/play?id=${id}` })
  },

  /** 保存进度（force=true 时立即写入，否则依赖节流） */
  saveProgress(force) {
    const { video, currentTime, duration } = this.data
    if (!video) return
    if (force || Date.now() - (this._lastSave || 0) > SAVE_INTERVAL) {
      storage.updateProgress(video.id, currentTime, duration)
      this._lastSave = Date.now()
    }
  },

  onShareAppMessage() {
    const { video, episodeIndex } = this.data
    if (!video) {
      return { title: '视界影院', path: '/pages/index/index' }
    }
    return {
      title: `${video.title} · ${video.episodes[episodeIndex].title}`,
      path: `/pages/play/play?id=${video.id}&ep=${episodeIndex}`,
      imageUrl: video.cover
    }
  },

  onShareTimeline() {
    const { video } = this.data
    return {
      title: video ? video.title : '视界影院',
      query: video ? `id=${video.id}` : '',
      imageUrl: video ? video.cover : ''
    }
  }
})
