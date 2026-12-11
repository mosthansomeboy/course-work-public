Page({
  data: {
    // 存放 1~5 的九九乘法表（按行分组）
    table: []
  },

  onLoad() {
    const max = 5; // 只打印到 5
    const table = [];

    for (let i = 1; i <= max; i++) {
      const row = [];
      for (let j = 1; j <= i; j++) {
        row.push({
          left: j,
          right: i,
          result: i * j
        });
      }
      table.push(row);
    }

    this.setData({ table });
  }
})
