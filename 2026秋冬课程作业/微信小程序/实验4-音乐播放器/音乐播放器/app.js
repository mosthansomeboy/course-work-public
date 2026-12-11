App({
  globalData: {
    // 预留全局数据位：后续可放用户信息、主题配置等
  },

  onLaunch() {
    // 允许静音开关下仍然播放（部分机型需要）
    if (wx.setInnerAudioOption) {
      wx.setInnerAudioOption({
        obeyMuteSwitch: false,
        mixWithOther: false,
        fail: () => {
          // 低版本基础库不支持该 API，忽略即可
        }
      })
    }
  }
});
