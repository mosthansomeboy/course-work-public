Page({
  data: {
    num1: '',    // 第一个数（输入框内容）
    num2: '',    // 第二个数（输入框内容）
    expr: '',    // 计算式快照，如 "3 + 5 ="
    result: null // 计算结果，未计算时为 null
  },

  // 第一个输入框内容变化
  onInputNum1(e) {
    this.setData({ num1: e.detail.value })
  },

  // 第二个输入框内容变化
  onInputNum2(e) {
    this.setData({ num2: e.detail.value })
  },

  // 计算两个数的和
  onCalculate() {
    const { num1, num2 } = this.data

    // 校验：是否有输入
    if (num1.trim() === '' || num2.trim() === '') {
      wx.showToast({ title: '请先输入两个数', icon: 'none' })
      return
    }

    const a = Number(num1)
    const b = Number(num2)

    // 校验：是否为有效数字
    if (isNaN(a) || isNaN(b)) {
      wx.showToast({ title: '请输入有效的数字', icon: 'none' })
      return
    }

    // 求和，保留 10 位小数，避免 0.1 + 0.2 = 0.30000000000000004 之类的浮点误差
    const sum = Math.round((a + b) * 1e10) / 1e10

    this.setData({
      expr: `${num1} + ${num2} =`,
      result: sum
    })
  },

  // 重置输入与结果
  onReset() {
    this.setData({
      num1: '',
      num2: '',
      expr: '',
      result: null
    })
  }
})
