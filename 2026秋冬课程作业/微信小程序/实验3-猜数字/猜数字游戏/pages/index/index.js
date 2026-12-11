// pages/index/index.js
Page({
  data: {
    inputValue: '',      // 输入框内容
    message: '',         // 提示消息
    messageType: 'info', // 提示类型：info / warn / success
    guessCount: 0,       // 已猜次数
    history: [],         // 猜测记录
    gameOver: false      // 是否已猜对
  },

  // 页面加载时开始一局新游戏
  onLoad() {
    this.startGame();
  },

  // 开始/重新开始游戏：随机生成 1~10 的数字
  startGame() {
    const target = Math.floor(Math.random() * 10) + 1;
    this.setData({
      target,
      inputValue: '',
      message: '游戏开始！输入 1~10 之间的数字猜一猜吧',
      messageType: 'info',
      guessCount: 0,
      history: [],
      gameOver: false
    });
  },

  // 监听输入
  onInput(e) {
    this.setData({ inputValue: e.detail.value });
  },

  // 提交猜测
  submitGuess() {
    if (this.data.gameOver) return;

    const raw = this.data.inputValue.trim();
    const value = parseInt(raw, 10);

    // 输入校验
    if (raw === '' || isNaN(value)) {
      this.setData({ message: '请输入一个数字', messageType: 'warn' });
      return;
    }
    if (value < 1 || value > 10) {
      this.setData({ message: '请输入 1~10 之间的数字', messageType: 'warn' });
      return;
    }

    const guessCount = this.data.guessCount + 1;
    let message = '';
    let messageType = 'warn';
    let gameOver = false;
    let label = '';

    // 比较大小
    if (value > this.data.target) {
      message = value + ' 大了！再猜小一点';
      label = '大了';
    } else if (value < this.data.target) {
      message = value + ' 小了！再猜大一点';
      label = '小了';
    } else {
      message = '恭喜你，猜对了！答案就是 ' + value + '，共猜了 ' + guessCount + ' 次';
      messageType = 'success';
      label = '正确';
      gameOver = true;
    }

    // 新记录插到最前面
    const history = [{ value, label, isCorrect: gameOver }].concat(this.data.history);

    this.setData({
      guessCount,
      message,
      messageType,
      gameOver,
      history,
      inputValue: ''
    });
  },

  // 重新开始
  restart() {
    this.startGame();
  }
});
