const { formatDurationCN, formatCount } = require('../../utils/format')

Component({
  options: {
    addGlobalClass: true
  },

  properties: {
    video: {
      type: Object,
      value: null
    },
    /** 是否展示左侧排名序号 */
    rank: {
      type: Number,
      value: 0
    }
  },

  data: {
    durationText: '',
    viewsText: '',
    scoreText: '',
    tagText: ''
  },

  observers: {
    video(video) {
      if (!video) return
      this.setData({
        durationText: formatDurationCN(video.duration),
        viewsText: formatCount(video.views),
        scoreText: Number(video.score || 0).toFixed(1),
        tagText: (video.tags && video.tags[0]) || video.categoryName || ''
      })
    }
  },

  methods: {
    /** 点击卡片进入播放页 */
    onTap() {
      const { video } = this.data
      if (!video) return
      wx.navigateTo({
        url: `/pages/play/play?id=${video.id}`
      })
    }
  }
})
