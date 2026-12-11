// pages/skills/skills.js
const resume = require('../../utils/resume');

Page({
  data: {
    radar: resume.radar,
    skills: resume.skills,
    visibleSkills: resume.skills,
    toolkit: resume.toolkit,
    onlyCore: false,
    avgScore: 0,
    canvasW: 0,
    canvasH: 0
  },

  onLoad() {
    const avg = Math.round(
      resume.skills.reduce((sum, item) => sum + item.score, 0) / resume.skills.length
    );
    this.setData({ avgScore: avg });
  },

  onReady() {
    this.initRadar();
  },

  /** 初始化 canvas 2d 画布并按设备像素比缩放，避免高分屏模糊 */
  initRadar() {
    const query = wx.createSelectorQuery().in(this);
    query
      .select('#radarCanvas')
      .fields({ node: true, size: true })
      .exec((res) => {
        const item = res && res[0];
        if (!item || !item.node) {
          console.warn('[skills] 雷达图节点未就绪');
          return;
        }
        const canvas = item.node;
        const ctx = canvas.getContext('2d');
        let dpr = 2;
        try {
          dpr = wx.getWindowInfo().pixelRatio || 2;
        } catch (err) {
          console.warn('[skills] 获取像素比失败，回落 2x', err);
        }
        canvas.width = item.width * dpr;
        canvas.height = item.height * dpr;
        ctx.scale(dpr, dpr);

        this.ctx = ctx;
        this.box = { width: item.width, height: item.height };
        this.drawRadar();
      });
  },

  /** 绘制六边形雷达图：网格 + 数据多边形 + 轴标签 */
  drawRadar() {
    const ctx = this.ctx;
    if (!ctx || !this.box) return;

    const { labels, values } = this.data.radar;
    const cx = this.box.width / 2;
    const cy = this.box.height / 2 + 6;
    const radius = Math.min(this.box.width, this.box.height) / 2 - 42;
    const count = labels.length;
    const step = (Math.PI * 2) / count;
    const start = -Math.PI / 2;

    ctx.clearRect(0, 0, this.box.width, this.box.height);

    // 1. 同心网格
    ctx.lineWidth = 1;
    for (let level = 1; level <= 4; level += 1) {
      const r = (radius * level) / 4;
      ctx.beginPath();
      for (let i = 0; i < count; i += 1) {
        const angle = start + step * i;
        const x = cx + Math.cos(angle) * r;
        const y = cy + Math.sin(angle) * r;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.strokeStyle = level === 4 ? 'rgba(15,158,138,0.35)' : 'rgba(27,44,75,0.10)';
      ctx.stroke();
    }

    // 2. 轴线
    for (let i = 0; i < count; i += 1) {
      const angle = start + step * i;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + Math.cos(angle) * radius, cy + Math.sin(angle) * radius);
      ctx.strokeStyle = 'rgba(27,44,75,0.10)';
      ctx.stroke();
    }

    // 3. 数据多边形：填充 + 描边 + 顶点
    ctx.beginPath();
    for (let i = 0; i < count; i += 1) {
      const angle = start + step * i;
      const r = (radius * Math.min(values[i], 100)) / 100;
      const x = cx + Math.cos(angle) * r;
      const y = cy + Math.sin(angle) * r;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.fillStyle = 'rgba(15,158,138,0.18)';
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#0f9e8a';
    ctx.stroke();

    for (let i = 0; i < count; i += 1) {
      const angle = start + step * i;
      const r = (radius * Math.min(values[i], 100)) / 100;
      ctx.beginPath();
      ctx.arc(cx + Math.cos(angle) * r, cy + Math.sin(angle) * r, 3, 0, Math.PI * 2);
      ctx.fillStyle = '#ffffff';
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = '#0f9e8a';
      ctx.stroke();
    }

    // 4. 轴标签
    ctx.font = '12px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (let i = 0; i < count; i += 1) {
      const angle = start + step * i;
      const lx = cx + Math.cos(angle) * (radius + 26);
      const ly = cy + Math.sin(angle) * (radius + 22);
      ctx.fillStyle = '#5a6b85';
      ctx.fillText(labels[i], lx, ly);
    }
  },

  /** 开关：仅显示核心技能 */
  handleCoreChange(e) {
    const onlyCore = e.detail.value;
    const visibleSkills = onlyCore
      ? this.data.skills.filter((item) => item.core)
      : this.data.skills;
    this.setData({ onlyCore, visibleSkills });
  },

  handleToolTap(e) {
    const tool = this.data.toolkit[e.currentTarget.dataset.index];
    wx.showToast({ title: tool ? tool.desc : '', icon: 'none' });
  },

  onShareAppMessage() {
    return {
      title: `${resume.profile.name} · 能力面板`,
      path: '/pages/skills/skills'
    };
  }
});
