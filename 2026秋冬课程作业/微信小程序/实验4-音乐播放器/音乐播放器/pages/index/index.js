const playlist = require('../../utils/playlist');

// 播放模式定义，按顺序循环切换
const MODES = [
  { key: 'loop', text: '顺序播放' },
  { key: 'single', text: '单曲循环' },
  { key: 'random', text: '随机播放' }
];

// 本地导入曲目使用的备用配色
const LOCAL_COLORS = [
  ['#f97316', '#ef4444'],
  ['#a855f7', '#6366f1'],
  ['#10b981', '#0ea5e9'],
  ['#f43f5e', '#8b5cf6']
];

/**
 * 秒 -> mm:ss
 * @param {number} seconds 秒
 * @returns {string}
 */
function formatTime(seconds) {
  const value = Number(seconds);
  if (!isFinite(value) || value <= 0) {
    return '00:00';
  }
  const total = Math.floor(value);
  const minutes = Math.floor(total / 60);
  const rest = total % 60;
  return `${String(minutes).padStart(2, '0')}:${String(rest).padStart(2, '0')}`;
}

/**
 * 取歌曲名首字符，作为"字母唱片"封面文字
 * @param {string} title 歌曲名
 * @returns {string}
 */
function getInitial(title) {
  const text = String(title || '').trim();
  return text ? text.charAt(0).toUpperCase() : '♪';
}

Page({
  data: {
    songs: [],           // 完整歌单
    currentIndex: 0,     // 当前曲目下标
    current: {           // 当前曲目对象（给默认值避免首屏取色报错）
      title: '',
      artist: '',
      letter: '♪',
      color: ['#5f7cff', '#9b6cff']
    },
    isPlaying: false,    // 播放状态
    progress: 0,         // 进度百分比 0 - 100
    currentTime: '00:00',// 已播放时长
    duration: '00:00',   // 总时长
    isDragging: false,   // 是否正在拖动进度条
    modeIndex: 0,        // 当前播放模式下标
    modeText: MODES[0].text,
    showList: false,     // 歌单面板是否展开
    loading: false       // 音频加载中
  },

  // 不参与渲染实例数据，挂在页面实例上即可
  audioCtx: null,

  onLoad() {
    // 预处理内置歌单：补齐封面首字
    const songs = playlist.map((song) => {
      return Object.assign({}, song, { letter: getInitial(song.title) });
    });

    this.setData(
      {
        songs,
        currentIndex: 0,
        current: songs[0] || {}
      },
      () => {
        this.initAudio();
        // 页面进入时先加载第一首的元信息（不自动播放，避免被系统拦截）
        this.loadSong(0, false);
      }
    );
  },

  onUnload() {
    this.destroyAudio();
  },

  /**
   * 初始化全局唯一的音频上下文
   */
  initAudio() {
    if (this.audioCtx) {
      return;
    }

    const ctx = wx.createInnerAudioContext();
    ctx.autoplay = false;
    ctx.obeyMuteSwitch = false;

    ctx.onPlay(() => {
      this.setData({ isPlaying: true, loading: false });
    });

    ctx.onPause(() => {
      this.setData({ isPlaying: false });
    });

    ctx.onStop(() => {
      // stop 只出现在主动切歌时，此处不强行改 isPlaying，
      // 避免与紧随其后的 play 回调互相覆盖造成图标闪烁
    });

    ctx.onWaiting(() => {
      this.setData({ loading: true });
    });

    ctx.onCanplay(() => {
      this.setData({ loading: false });
      this.syncDuration();
    });

    ctx.onTimeUpdate(() => {
      // 拖动进度条期间不让播放进度覆盖手指位置
      if (this.data.isDragging) {
        return;
      }
      const duration = Number(ctx.duration) || 0;
      const currentTime = Number(ctx.currentTime) || 0;
      const progress = duration > 0 ? (currentTime / duration) * 100 : 0;

      this.setData({
        progress: Math.min(100, Math.round(progress * 10) / 10),
        currentTime: formatTime(currentTime),
        duration: formatTime(duration)
      });
    });

    ctx.onEnded(() => {
      this.handleTrackEnd();
    });

    ctx.onError((err) => {
      console.error('[audio error]', err);
      this.setData({ isPlaying: false, loading: false });
      wx.showToast({
        title: '音频加载失败，可尝试导入本地音乐',
        icon: 'none',
        duration: 2500
      });
    });

    this.audioCtx = ctx;
  },

  destroyAudio() {
    if (this.audioCtx) {
      this.audioCtx.destroy();
      this.audioCtx = null;
    }
  },

  /**
   * 加载指定下标的歌曲
   * @param {number} index 目标下标（支持越界环绕）
   * @param {boolean} autoplay 是否立即播放
   */
  loadSong(index, autoplay) {
    const songs = this.data.songs;
    if (!songs.length) {
      return;
    }

    const safeIndex = ((index % songs.length) + songs.length) % songs.length;
    const song = songs[safeIndex];

    this.setData({
      currentIndex: safeIndex,
      current: song,
      progress: 0,
      currentTime: '00:00',
      duration: '00:00',
      loading: autoplay === true
    });

    const ctx = this.audioCtx;
    if (!ctx) {
      return;
    }

    ctx.stop();
    ctx.src = song.src;

    if (autoplay) {
      ctx.play();
    }
  },

  /**
   * 播放 / 暂停
   */
  togglePlay() {
    const ctx = this.audioCtx;
    const song = this.data.current;
    if (!ctx || !song || !song.src) {
      wx.showToast({ title: '暂无可播放的歌曲', icon: 'none' });
      return;
    }

    // 切歌后 src 与当前曲目不一致时先对齐，避免播放上一首的残留音源
    if (ctx.src !== song.src) {
      ctx.src = song.src;
    }

    if (this.data.isPlaying) {
      ctx.pause();
    } else {
      ctx.play();
    }
  },

  /**
   * 上一首
   */
  onPrev() {
    if (this.data.songs.length <= 1) {
      return;
    }
    this.loadSong(this.data.currentIndex - 1, true);
  },

  /**
   * 下一首
   */
  onNext() {
    if (this.data.songs.length <= 1) {
      return;
    }
    this.loadSong(this.data.currentIndex + 1, true);
  },

  /**
   * 切歌
   */
  onSelectSong(e) {
    const index = Number(e.currentTarget.dataset.index);
    if (!isFinite(index) || index < 0 || index >= this.data.songs.length) {
      return;
    }

    if (index === this.data.currentIndex) {
      // 点击当前曲目时切换播放状态即可
      this.togglePlay();
    } else {
      this.loadSong(index, true);
    }

    this.setData({ showList: false });
  },

  /**
   * 切换播放模式：顺序 -> 单曲 -> 随机
   */
  onSwitchMode() {
    const next = (this.data.modeIndex + 1) % MODES.length;
    this.setData({
      modeIndex: next,
      modeText: MODES[next].text
    });
  },

  /**
   * 一首播放结束后的行为
   */
  handleTrackEnd() {
    const mode = MODES[this.data.modeIndex].key;

    if (mode === 'single') {
      // 单曲循环直接重播当前音源，结束后再 play() 会从头开始
      const ctx = this.audioCtx;
      this.setData({ progress: 0, currentTime: '00:00' });
      if (ctx) {
        ctx.play();
      }
      return;
    }

    if (mode === 'random' && this.data.songs.length > 1) {
      let nextIndex = this.data.currentIndex;
      // 避免随机到当前曲目
      while (nextIndex === this.data.currentIndex) {
        nextIndex = Math.floor(Math.random() * this.data.songs.length);
      }
      this.loadSong(nextIndex, true);
      return;
    }

    this.loadSong(this.data.currentIndex + 1, true);
  },

  /**
   * 播放结束后同步一次总时长（部分机型 duration 在 timeUpdate 才就绪）
   */
  syncDuration() {
    const ctx = this.audioCtx;
    if (!ctx) {
      return;
    }
    const duration = Number(ctx.duration) || 0;
    if (duration > 0) {
      this.setData({ duration: formatTime(duration) });
    }
  },

  /**
   * 拖动进度条中
   */
  onSeekChanging(e) {
    const value = Number(e.detail.value) || 0;
    this.setData({ isDragging: true, progress: value });
  },

  /**
   * 拖动进度条结束 -> 跳转播放位置
   */
  onSeekChange(e) {
    const ctx = this.audioCtx;
    const value = Number(e.detail.value) || 0;
    const duration = ctx ? Number(ctx.duration) || 0 : 0;

    if (ctx && duration > 0) {
      ctx.seek((value / 100) * duration);
    }

    this.setData({ isDragging: false });
  },

  /**
   * 打开 / 关闭歌单面板
   */
  onToggleList() {
    this.setData({ showList: !this.data.showList });
  },

  onCloseList() {
    this.setData({ showList: false });
  },

  /**
   * 从聊天记录导入本地音频文件
   * 选中的文件拿到的是临时路径，本次小程序运行内可直接播放
   */
  onImportLocal() {
    wx.chooseMessageFile({
      count: 20,
      type: 'file',
      extension: ['mp3', 'm4a', 'wav', 'aac', 'flac', 'ogg'],
      success: (res) => {
        const files = (res.tempFiles || []).filter((file) => file && file.path);
        if (!files.length) {
          return;
        }

        const startIndex = this.data.songs.length;
        const added = files.map((file, i) => {
          const rawName = file.name || '本地音乐';
          const title = rawName.replace(/\.[^./]+$/, '');

          return {
            id: `local-${Date.now()}-${i}`,
            title,
            artist: '本地导入',
            color: LOCAL_COLORS[(startIndex + i) % LOCAL_COLORS.length],
            letter: getInitial(title),
            src: file.path
          };
        });

        this.setData({ songs: this.data.songs.concat(added) });
        wx.showToast({
          title: `已导入 ${added.length} 首`,
          icon: 'none'
        });
      },
      fail: (err) => {
        // 用户主动取消也会走 fail，这里只做轻提示
        console.warn('[chooseMessageFile fail]', err);
        wx.showToast({ title: '未选择文件', icon: 'none' });
      }
    });
  },

  /**
   * 阻止面板内部点击穿透到遮罩
   */
  noop() {}
});
