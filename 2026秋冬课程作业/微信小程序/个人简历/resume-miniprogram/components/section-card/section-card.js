// components/section-card/section-card.js
// 通用分组卡片：统一标题样式与"更多"入口，页面只需传标题与 slot 内容
Component({
  properties: {
    title: {
      type: String,
      value: ''
    },
    extra: {
      type: String,
      value: ''
    },
    flush: {
      // 内容是否贴边（去掉内边距，用于整块列表）
      type: Boolean,
      value: false
    }
  },

  methods: {
    handleExtraTap() {
      this.triggerEvent('extratap');
    }
  }
});
