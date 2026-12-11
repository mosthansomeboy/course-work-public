# -*- coding: utf-8 -*-
"""首页两张效果图的 HTML 片段。"""
from shots_common import capsule, status

INDEX_TOP = f"""
<div class="hero">
  <div class="grid"></div><div class="glow a"></div><div class="glow b"></div>
  {status()}
  <div class="nav" style="justify-content:flex-start; padding-left:16px;">
    <span style="font-size:16px;font-weight:600;letter-spacing:1px;color:#fff;">个人简历</span>
    <span style="margin-left:8px;font-size:10px;letter-spacing:2px;color:rgba(255,255,255,.42);font-family:Consolas,monospace;">RESUME / 2026</span>
    {capsule(True)}
  </div>
  <div class="hero-main">
    <div class="profile">
      <div class="avatar-wrap"><div class="avatar">苏</div><div class="badge">CET6</div></div>
      <div class="p-info">
        <div class="name-line"><span class="name">苏某某</span><span class="name-meta">男 &middot; 21岁</span></div>
        <div class="tagline">严谨细致 &middot; 擅长问题排查 &middot; 团队协作良好</div>
        <div class="chips"><span class="tag dark">求职意向 网络 / 系统安全</span></div>
      </div>
    </div>
    <div class="meta">
      <div><span class="k">期望城市</span><span class="v">北京</span></div>
      <div><span class="k">期望薪资</span><span class="v">6-11K</span></div>
      <div><span class="k">当前学历</span><span class="v">本科在读</span></div>
    </div>
    <div class="swiper">
      <div class="hl">
        <span class="kicker">实习 &middot; 2026.06 - 2026.09</span>
        <span class="h-title">渗透测试岗，沉淀 100+ 条测试数据</span>
        <span class="h-desc">宁波敷朴安全技术有限公司实习，负责目标信息收集与资产梳理，完成端口、服务与技术栈探测。</span>
      </div>
    </div>
    <div class="dots"><i class="on"></i><i></i><i></i></div>
    <div class="actions"><button class="b1">分享简历</button><button class="b2">电话沟通</button></div>
  </div>
</div>
<div class="stat">
  <div><b>20<i>%</i></b><span>专业排名</span></div>
  <div><b>3<i>个月</i></b><span>安全实习</span></div>
  <div><b>100<i>+</i></b><span>测试数据</span></div>
</div>
<div class="grid-card">
  <div class="g-item"><span class="gi blue">学</span><span class="gt"><b>教育背景</b><em>中原工学院</em></span><span class="ga">&#8250;</span></div>
  <div class="g-item"><span class="gi teal">攻</span><span class="gt"><b>实习经历</b><em>渗透测试</em></span><span class="ga">&#8250;</span></div>
  <div class="g-item"><span class="gi indigo">能</span><span class="gt"><b>技能面板</b><em>六维能力</em></span><span class="ga">&#8250;</span></div>
</div>
"""

INDEX_TOP_CSS = """
.hero { position:relative; overflow:hidden; padding-bottom:62px;
  background:linear-gradient(150deg,#0A1830 0%,#123253 46%,#0C5C5A 100%); border-radius:0 0 24px 24px; }
.hero .grid { position:absolute; inset:0;
  background-image:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px);
  background-size:24px 24px; }
.hero .glow { position:absolute; border-radius:50%; filter:blur(30px); }
.hero .glow.a { width:190px; height:190px; top:-60px; right:-50px; background:rgba(51,214,192,.32); }
.hero .glow.b { width:160px; height:160px; top:90px; left:-70px; background:rgba(47,107,255,.28); }
.hero-main { position:relative; padding:15px 20px 0; }
.profile { display:flex; align-items:center; }
.avatar-wrap { position:relative; width:68px; height:68px; border-radius:50%; padding:3px;
  background:linear-gradient(140deg,rgba(51,214,192,.9),rgba(47,107,255,.85));
  box-shadow:0 8px 20px rgba(6,20,44,.45), inset 0 0 0 1px rgba(255,255,255,.4); flex-shrink:0; }
.avatar { width:100%; height:100%; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-size:27px; font-weight:700; color:#fff; letter-spacing:1px;
  background:radial-gradient(120% 120% at 30% 20%,#1B3D63 0%,#0B1B34 100%); }
.badge { position:absolute; left:50%; bottom:-6px; transform:translateX(-50%); height:15px; line-height:15px;
  padding:0 7px; border-radius:8px; font-size:9px; font-weight:600; color:#062B2A; background:#33D6C0;
  white-space:nowrap; }
.p-info { margin-left:14px; }
.name { font-size:27px; font-weight:700; color:#fff; letter-spacing:2px; }
.name-meta { font-size:11px; color:rgba(255,255,255,.58); margin-left:8px; }
.tagline { font-size:11.5px; color:rgba(255,255,255,.72); margin-top:4px; }
.chips { margin-top:8px; }
.meta { display:flex; margin-top:18px; padding-top:13px; border-top:1px solid rgba(255,255,255,.1); }
.meta > div { flex:1; display:flex; flex-direction:column; }
.meta > div + div { padding-left:12px; border-left:1px solid rgba(255,255,255,.08); }
.meta .k { font-size:9.5px; color:rgba(255,255,255,.45); letter-spacing:.5px; }
.meta .v { margin-top:2px; font-size:14px; font-weight:600; color:#fff; }
.swiper { height:125px; margin-top:15px; }
.hl { height:113px; padding:13px 14px; border-radius:12px; background:rgba(255,255,255,.08);
  border:1px solid rgba(255,255,255,.14); }
.kicker { display:block; font-size:9.5px; color:#33D6C0; letter-spacing:.5px; }
.h-title { display:block; margin-top:4px; font-size:15px; font-weight:600; line-height:1.4; color:#fff; }
.h-desc { display:block; margin-top:3px; font-size:11px; line-height:1.6; color:rgba(255,255,255,.62); }
.dots { display:flex; justify-content:center; gap:3px; }
.dots i { width:5px; height:5px; border-radius:3px; background:rgba(255,255,255,.24); }
.dots i.on { width:17px; background:#33D6C0; }
.actions { display:flex; gap:10px; margin-top:14px; }
.actions button { flex:1; height:42px; border:none; border-radius:21px; font-size:13px; font-weight:600; font-family:inherit; }
.b1 { color:#fff; background:linear-gradient(120deg,#0F9E8A,#1FBFA5 60%,#2F6BFF); box-shadow:0 6px 13px rgba(15,158,138,.28); }
.b2 { color:rgba(255,255,255,.9); background:rgba(255,255,255,.1); border:1px solid rgba(255,255,255,.22) !important; }
.stat { position:relative; z-index:3; display:flex; margin:-48px 4px 0; padding:15px 0; border-radius:14px;
  background:#fff; box-shadow:0 10px 25px rgba(10,28,60,.12); }
.stat > div { flex:1; display:flex; flex-direction:column; align-items:center; }
.stat > div + div { border-left:1px solid #EEF2F8; }
.stat b { font-size:20px; font-weight:700; line-height:1; font-family:"DIN Alternate",Consolas,monospace; }
.stat b i { font-style:normal; font-size:11px; font-weight:600; color:#0F9E8A; margin-left:1px; }
.stat span { margin-top:5px; font-size:10.5px; color:#8A94A6; }
.grid-card { margin:14px 4px 0; padding:5px 14px; border-radius:14px; background:#fff; box-shadow:0 8px 22px rgba(16,32,64,.07); }
.g-item { display:flex; align-items:center; padding:12px 0; }
.g-item + .g-item { border-top:1px solid #F0F4FA; }
.gi { width:36px; height:36px; border-radius:11px; display:flex; align-items:center; justify-content:center;
  font-size:15px; font-weight:600; flex-shrink:0; }
.gi.blue { color:#2F6BFF; background:rgba(47,107,255,.1); }
.gi.teal { color:#0F9E8A; background:rgba(15,158,138,.1); }
.gi.indigo { color:#635BFF; background:rgba(99,91,255,.1); }
.gt { flex:1; margin-left:11px; display:flex; flex-direction:column; }
.gt b { font-size:14px; font-weight:600; color:#1B2C4B; }
.gt em { font-style:normal; margin-top:1px; font-size:10px; color:#A2ADC0; }
.ga { font-size:17px; color:#C8D2E2; }
"""

INDEX_SCROLL = f"""
<div class="fixed-nav">{status('dark')}<div class="nav">个人简历{capsule(False)}</div></div>
<div class="page" style="padding-top:76px;">
  <div class="sec-head"><h1>主要经历</h1><p>INTERNSHIP &middot; SERVICE</p></div>
  <div class="card" style="margin-top:12px;">
    <div class="tl">
      <div class="tl-item">
        <div class="axis"><i></i><span></span></div>
        <div class="tl-body">
          <div class="tl-h"><b>渗透测试 &middot; 实习生</b><em>2026.06 - 2026.09</em></div>
          <span class="org">宁波敷朴安全技术有限公司</span>
          <span class="desc">协助团队对 Web 应用及系统开展渗透测试，负责目标信息收集与资产梳理，完成端口、服务及技术栈探测，整理测试数据 100+ 条。</span>
        </div>
      </div>
      <div class="tl-item">
        <div class="axis"><i></i></div>
        <div class="tl-body" style="padding-bottom:0;">
          <div class="tl-h"><b>部长 &middot; 青年志愿者服务总队</b><em>2024.11 - 至今</em></div>
          <span class="org">网络空间安全学院</span>
          <span class="desc">负责各类会议组织，并完成各位成员的日常化考核，协调各部门运营与支队资料建档。</span>
        </div>
      </div>
    </div>
    <div class="more">查看全部经历 &nbsp;&#8250;</div>
  </div>
  <div class="card edu-card">
    <div class="edu-top"><div class="logo blue">学</div>
      <div class="edu-info"><b>中原工学院</b><span>网络空间安全 &middot; 本科 &middot; 2024 - 2028</span></div>
    </div>
    <div class="rank-line"><span>专业排名</span><b>前 20%</b></div>
    <div class="track"><i style="width:80%"></i></div>
  </div>

  <div class="tool-strip">
    <div class="strip-hd"><span>核心工具</span><em>4 项</em></div>
    <div class="chips"><span class="chip">Burp Suite</span><span class="chip">Nmap</span><span class="chip">Metasploit</span><span class="chip">Python</span></div>
  </div>

  <div class="mailbar">
    <div><span class="ml">邮箱</span><span class="mv">202428******@zut.edu.cn</span></div>
    <button class="mb">复制</button>
  </div>
  <div class="foot">点击底部「联系」可直接投递岗位意向</div>
</div>
"""

INDEX_SCROLL_CSS = """
.fixed-nav { position:absolute; top:0; left:0; right:0; z-index:20; background:rgba(255,255,255,.96);
  box-shadow:0 6px 18px rgba(16,32,64,.06); }
.fixed-nav .nav { color:#0A1830; }
.sec-head h1 { font-size:22px; font-weight:700; letter-spacing:1px; }
.sec-head p { margin-top:3px; font-size:9.5px; color:#A8B2C4; letter-spacing:1.4px; }
.tl-item { display:flex; }
.axis { width:18px; flex-shrink:0; display:flex; flex-direction:column; align-items:center; padding-top:5px; }
.axis i { width:7px; height:7px; border-radius:50%; background:#0F9E8A; box-shadow:0 0 0 3px rgba(15,158,138,.12); }
.axis span { flex:1; width:1px; margin:4px 0 -3px; background:linear-gradient(180deg,rgba(15,158,138,.35),rgba(15,158,138,0)); }
.tl-body { flex:1; padding-bottom:16px; }
.tl-h { display:flex; align-items:baseline; justify-content:space-between; }
.tl-h b { font-size:13.5px; font-weight:600; color:#16233A; }
.tl-h em { font-style:normal; font-size:9.5px; color:#A2ADC0; white-space:nowrap; margin-left:6px; }
.org { display:block; margin-top:2px; font-size:11px; color:#0F9E8A; }
.desc { display:block; margin-top:4px; font-size:11px; line-height:1.68; color:#6B7A93; text-align:justify; }
.more { margin-top:4px; padding-top:12px; border-top:1px solid #F0F4FA; text-align:center;
  font-size:10.5px; color:#9AA6BA; }
.mailbar { display:flex; align-items:center; justify-content:space-between; margin-top:12px; padding:12px 14px;
  border-radius:12px; background:linear-gradient(120deg,rgba(15,158,138,.08),rgba(47,107,255,.08));
  border:1px solid rgba(15,158,138,.16); }
.mailbar > div { display:flex; flex-direction:column; min-width:0; }
.ml { font-size:9.5px; color:#8A94A6; }
.mv { margin-top:1px; font-size:12px; color:#123253; font-family:Consolas,monospace; }
.mb { flex-shrink:0; height:28px; padding:0 13px; border:none; border-radius:14px; font-size:11px;
  color:#fff; background:#0F9E8A; font-family:inherit; margin-left:9px; }
.foot { padding:18px 0 8px; text-align:center; font-size:10px; color:#B3BCCC; }
.edu-card { margin-top:12px; padding:14px 16px; }
.edu-top { display:flex; align-items:center; }
.logo.blue { width:36px; height:36px; border-radius:9px; display:flex; align-items:center; justify-content:center;
  font-size:14px; font-weight:600; color:#fff; background:linear-gradient(140deg,#4B7DFF,#1A3F9E); flex-shrink:0; }
.edu-info { margin-left:10px; }
.edu-info b { display:block; font-size:14px; font-weight:600; color:#14213A; }
.edu-info span { display:block; margin-top:2px; font-size:10px; color:#8A94A6; }
.rank-line { display:flex; align-items:baseline; justify-content:space-between; margin-top:11px; margin-bottom:5px; }
.rank-line span { font-size:10.5px; color:#8A94A6; }
.rank-line b { font-size:12px; font-weight:600; color:#0F9E8A; }
.tool-strip { margin-top:12px; padding:13px 14px; border-radius:12px; background:#fff; box-shadow:0 8px 22px rgba(16,32,64,.07); }
.strip-hd { display:flex; align-items:baseline; justify-content:space-between; }
.strip-hd span { font-size:12px; font-weight:600; color:#16233A; }
.strip-hd em { font-style:normal; font-size:9.5px; color:#B3BCCC; }
.chips { display:flex; flex-wrap:wrap; margin-top:8px; }
.chip { height:24px; line-height:24px; padding:0 10px; margin:0 6px 6px 0; border-radius:12px;
  font-size:10.5px; color:#2F6BFF; background:rgba(47,107,255,.08); font-family:Consolas,monospace; }
"""
