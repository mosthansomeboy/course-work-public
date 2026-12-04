# -*- coding: utf-8 -*-
"""经历、技能、联系三个页面的 HTML 片段。"""
from shots_common import dark_chrome

TABS_CSS = """
.tabs { display:flex; margin:12px 0 13px; padding:4px; border-radius:11px; background:#fff;
  box-shadow:0 6px 16px rgba(16,32,64,.06); }
.t { flex:1; display:flex; flex-direction:column; align-items:center; padding:6px 0 4px; border-radius:8px; }
.t.on { background:linear-gradient(120deg,rgba(15,158,138,.1),rgba(47,107,255,.08)); }
.t span { font-size:13px; color:#7B879B; }
.t.on span { color:#0B1B34; font-weight:600; }
.t i { width:14px; height:3px; margin-top:4px; border-radius:2px; background:transparent; }
.t.on i { width:22px; background:linear-gradient(90deg,#33D6C0,#0F9E8A); }
"""

EXP_CSS = """
.org-row { display:flex; align-items:center; }
.logo { width:44px; height:44px; border-radius:11px; display:flex; align-items:center; justify-content:center;
  font-size:15px; font-weight:600; color:#fff; flex-shrink:0; }
.logo.blue { background:linear-gradient(140deg,#4B7DFF,#1A3F9E); }
.logo.teal { background:linear-gradient(140deg,#33D6C0,#0A7A6C); }
.logo.indigo { background:linear-gradient(140deg,#8A7BFF,#4032B5); }
.org-main { flex:1; margin-left:11px; display:flex; flex-direction:column; min-width:0; }
.org-main b { font-size:15.5px; font-weight:600; color:#14213A; line-height:1.35; word-break:break-all; }
.org-main .period { font-style:normal; margin-top:3px; font-size:9.5px; color:#A8B2C4; }
.org-main span { margin-top:2px; font-size:11px; color:#0F9E8A; }
.org-row em { font-style:normal; font-size:9.5px; color:#A8B2C4; white-space:nowrap; margin-left:6px; }
.rank { margin-top:13px; padding:12px; border-radius:10px; background:#F7FAFE; }
.rank-h { display:flex; align-items:baseline; justify-content:space-between; margin-bottom:8px; }
.rank-h span { font-size:11px; color:#8A94A6; }
.rank-h b { font-size:13px; font-weight:600; color:#0F9E8A; }
.rank-tip { display:block; margin-top:6px; font-size:9.5px; color:#A8B2C4; }
.divider { height:1px; margin:15px 0 12px; background:#EEF2F8; }
.tags { display:flex; flex-wrap:wrap; }
.bullet { display:flex; align-items:flex-start; margin-bottom:9px; }
.bullet i { flex-shrink:0; width:18px; height:18px; margin:1px 7px 0 0; border-radius:50%; text-align:center;
  font-style:normal; font-size:9.5px; line-height:18px; color:#8A94A6; background:#EFF3FA; }
.bullet span { flex:1; font-size:11.5px; line-height:1.72; color:#5A6B85; text-align:justify; }
.strip { display:flex; flex-direction:column; margin-top:3px; padding:11px 12px; border-radius:9px;
  background:linear-gradient(120deg,rgba(15,158,138,.09),rgba(47,107,255,.07)); border-left:3px solid #0F9E8A; }
.strip span { font-size:9.5px; color:#8A94A6; }
.strip b { margin-top:3px; font-size:12px; font-weight:600; color:#123253; }
"""

EXP_EDU_BODY = """
  <div class="card">
    <div class="org-row">
      <div class="logo blue">学</div>
      <div class="org-main"><b>中原工学院</b><span>网络空间安全 &middot; 本科</span></div>
      <em>2024 - 2028</em>
    </div>
    <div class="rank">
      <div class="rank-h"><span>专业排名</span><b>专业排名前 20%</b></div>
      <div class="track"><i style="width:80%"></i></div>
      <span class="rank-tip">优于同专业 80% 的同学</span>
    </div>
    <div class="divider"></div>
    <div class="label">主修课程</div>
    <div class="tags"><span class="tag teal">计算机网络</span><span class="tag teal">网络信息安全</span><span class="tag teal">数据结构</span></div>
    <div class="label" style="margin-top:14px;">课程与实践</div>
    <div class="bullet"><i>1</i><span>Web 安全靶场实操：在 DVWA、Pikachu 靶场练习 OWASP Top10 漏洞复现，运用 Nmap、Burp Suite 开展信息搜集、漏洞扫描验证，记录漏洞复现步骤，整理测试文档。</span></div>
    <div class="bullet"><i>2</i><span>专业课程实践：完成计算机网络、Web 安全课程实验，掌握 TCP/IP、HTTP 协议基础；使用 Python、SQL 完成脚本练习，具备代码阅读能力。</span></div>
    <div class="bullet" style="margin-bottom:0;"><i>3</i><span>安全社群学习：持续关注网络安全最新漏洞与攻防技术，整理学习笔记，参与小组技术交流，具备良好文档整理与团队协作能力。</span></div>
  </div>
"""

EXP_JOB_BODY = """
  <div class="card">
    <div class="org-row">
      <div class="logo teal">攻</div>
      <div class="org-main"><b>宁波敷朴安全技术有限公司</b><span>渗透测试 &middot; 安全实习生</span><em class="period">2026.06 - 2026.09</em></div>
    </div>
    <div class="tags" style="margin-top:11px;"><span class="tag">Web 渗透</span><span class="tag">资产梳理</span><span class="tag">报告输出</span></div>
    <div class="divider"></div>
    <div class="label">工作内容</div>
    <div class="bullet"><i>1</i><span>协助团队对 Web 应用及系统开展渗透测试，负责目标信息收集与资产梳理，完成端口、服务及技术栈探测，整理测试数据 100+ 条。</span></div>
    <div class="bullet"><i>2</i><span>使用 Nmap、Burp Suite 等工具执行漏洞扫描，对 SQL 注入、XSS、越权等漏洞进行验证与复现，输出漏洞详情及影响评估。</span></div>
    <div class="bullet"><i>3</i><span>独立编写渗透测试报告，规范记录测试过程与漏洞复现步骤。</span></div>
    <div class="strip"><span>实习产出</span><b>渗透测试报告 1 份 &middot; 测试数据 100+ 条</b></div>
  </div>
"""


def tab_panel(active):
    tabs = ["教育", "实习", "社团", "证书"]
    items = "".join(
        f'<div class="t {"on" if i == active else ""}"><span>{t}</span><i></i></div>'
        for i, t in enumerate(tabs)
    )
    return dark_chrome("经历") + f"""<div class="page">
  <div class="head"><h1>经历档案</h1><p>EDUCATION &middot; PRACTICE &middot; SERVICE</p></div>
  <div class="tabs">{items}</div>
"""


SKILLS = dark_chrome("技能") + """
<div class="page" style="padding-top:6px;">
  <div class="head"><h1>能力面板</h1><p>SKILL RADAR &middot; SELF ASSESSMENT</p></div>
  <div class="card radar-card">
    <div class="r-hd">
      <div><b>六维能力</b><span>基于项目与课程实践的自评</span></div>
      <div class="score"><b>83</b><span>均分</span></div>
    </div>
    <svg id="radar" viewBox="0 0 295 215" width="295" height="215"></svg>
  </div>
  <div class="card" style="margin-top:14px;">
    <div class="s-hd"><b>技能熟练度</b><div class="sw"><span>只看核心</span><i></i></div></div>
    <div class="skill"><div class="sh"><div><b>Burp Suite</b><em>工具</em></div><span>熟练 &middot; 90</span></div><div class="track"><i style="width:90%"></i></div></div>
    <div class="skill"><div class="sh"><div><b>Nmap</b><em>工具</em></div><span>熟练 &middot; 88</span></div><div class="track"><i style="width:88%"></i></div></div>
    <div class="skill"><div class="sh"><div><b>Metasploit</b><em>工具</em></div><span>掌握 &middot; 78</span></div><div class="track"><i style="width:78%"></i></div></div>
    <div class="skill"><div class="sh"><div><b>Python 脚本</b><em>编程</em></div><span>掌握 &middot; 75</span></div><div class="track"><i style="width:75%"></i></div></div>
    <div class="skill" style="margin-bottom:0;"><div class="sh"><div><b>TCP/IP &middot; HTTP</b><em>协议</em></div><span>掌握 &middot; 80</span></div><div class="track"><i style="width:80%"></i></div></div>
    <div class="foot-note">数据为自评口径，可结合实际面试表现说明</div>
  </div>
</div>
"""

SKILLS_CSS = """
.radar-card { padding:16px 12px 8px; }
.r-hd { display:flex; align-items:flex-start; justify-content:space-between; padding:0 4px; }
.r-hd b { display:block; font-size:15px; font-weight:600; color:#14213A; }
.r-hd span { display:block; margin-top:3px; font-size:10px; color:#9AA6BA; }
.score { display:flex; align-items:baseline; }
.score b { font-size:21px; font-weight:700; color:#0F9E8A; line-height:1; font-family:"DIN Alternate",Consolas,monospace; }
.score span { margin-left:3px; font-size:9.5px; color:#9AA6BA; }
.s-hd { display:flex; align-items:center; justify-content:space-between; margin-bottom:12px; }
.s-hd b { font-size:15px; font-weight:600; color:#0B1B34; }
.s-hd b::before { content:''; display:inline-block; width:4px; height:13px; margin-right:7px;
  border-radius:2px; background:linear-gradient(180deg,#33D6C0,#0F9E8A); vertical-align:-1px; }
.sw { display:flex; align-items:center; }
.sw span { font-size:10px; color:#9AA6BA; margin-right:6px; }
.sw i { width:34px; height:19px; border-radius:10px; background:#E4E9F2; position:relative; }
.sw i::after { content:''; position:absolute; left:2px; top:2px; width:15px; height:15px; border-radius:50%;
  background:#fff; box-shadow:0 1px 3px rgba(0,0,0,.18); }
.skill { margin-bottom:13px; }
.sh { display:flex; align-items:baseline; justify-content:space-between; margin-bottom:5px; }
.sh > div { display:flex; align-items:center; }
.sh b { font-size:12.5px; font-weight:500; color:#16233A; }
.sh em { font-style:normal; margin-left:5px; padding:1px 5px; border-radius:4px; font-size:9px; color:#6F7D95; background:#F1F4FA; }
.sh span { font-size:10px; color:#8A94A6; }
.track i { background:linear-gradient(90deg,#33D6C0,#0F9E8A 60%,#2F6BFF); }
.foot-note { margin-top:5px; padding-top:9px; border-top:1px solid #F1F4FA; text-align:center;
  font-size:9.5px; color:#B3BCCC; }
.tools { display:flex; flex-wrap:wrap; justify-content:space-between; margin-top:12px; }
.tool { width:48.6%; margin-bottom:10px; padding:13px; border-radius:11px;
  background:linear-gradient(160deg,#fff,#F5F9FF); border:1px solid rgba(47,107,255,.08);
  box-shadow:0 5px 13px rgba(16,32,64,.05); }
.tool b { display:block; font-size:12.5px; font-weight:600; color:#14213A; }
.tool span { display:block; margin-top:3px; font-size:9.5px; color:#8A94A6; }
"""

RADAR_JS = """
const labels = ['渗透测试','漏洞挖掘','流量分析','脚本编程','报告输出','协作沟通'];
const values = [88,82,78,75,86,90];
const cx = 147.5, cy = 113.5, R = 65.5, n = 6;
const pt = (i, r) => { const a = -Math.PI/2 + Math.PI*2/n*i; return [cx + Math.cos(a)*r, cy + Math.sin(a)*r]; };
let s = '';
for (let lv = 1; lv <= 4; lv++) {
  const r = R*lv/4;
  const pts = Array.from({length:n}, (_, i) => pt(i, r).map(v => v.toFixed(1)).join(',')).join(' ');
  s += `<polygon points="${pts}" fill="none" stroke="${lv===4?'rgba(15,158,138,0.35)':'rgba(27,44,75,0.10)'}" stroke-width="1"/>`;
}
for (let i = 0; i < n; i++) { const p = pt(i, R);
  s += `<line x1="${cx}" y1="${cy}" x2="${p[0].toFixed(1)}" y2="${p[1].toFixed(1)}" stroke="rgba(27,44,75,0.10)" stroke-width="1"/>`; }
const dpts = values.map((v,i) => pt(i, R*Math.min(v,100)/100).map(x=>x.toFixed(1)).join(',')).join(' ');
s += `<polygon points="${dpts}" fill="rgba(15,158,138,0.18)" stroke="#0F9E8A" stroke-width="2"/>`;
values.forEach((v,i) => { const p = pt(i, R*Math.min(v,100)/100);
  s += `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3" fill="#fff" stroke="#0F9E8A" stroke-width="2"/>`; });
labels.forEach((t,i) => { const p = pt(i, R+24);
  s += `<text x="${p[0].toFixed(1)}" y="${p[1].toFixed(1)}" font-size="11" fill="#5A6B85" text-anchor="middle" dominant-baseline="middle">${t}</text>`; });
document.getElementById('radar').innerHTML = s;
"""

CONTACT = dark_chrome("联系") + """
<div class="page" style="padding-top:6px;">
  <div class="head"><h1>联系我</h1><p>CONTACT &middot; 24H 内回复</p></div>
  <div class="name-card">
    <div class="nc-glow"></div>
    <div class="nc-top">
      <div class="nc-avatar">苏</div>
      <div class="nc-info"><b>苏某某</b><span>网络 / 系统安全 &middot; 2026 届</span>
        <div class="nc-tags"><span class="tag dark">北京</span><span class="tag dark">6-11K</span></div>
      </div>
      <img class="qr" src="{QR}">
    </div>
    <div class="nc-lines">
      <div class="nc-line"><span class="k">电话</span><span class="v">138****0000</span><span class="c">复制</span></div>
      <div class="nc-line"><span class="k">邮箱</span><span class="v">202428******@zut.edu.cn</span><span class="c">复制</span></div>
    </div>
  </div>
  <div class="card form">
    <div class="f-title">发送岗位意向</div>
    <div class="field"><span>称呼</span><em class="ph">如：王女士 / 李经理</em></div>
    <div class="field"><span>联系方式</span><em class="ph">手机号或邮箱</em></div>
    <div class="field"><span>意向城市</span><em>北京 <i style="color:#C8D2E2;font-style:normal;">&#8250;</i></em></div>
    <div class="field block"><span>求职类型</span>
      <div class="radios"><label><i class="on"></i>实习</label><label><i></i>校招</label><label><i></i>社招</label></div>
    </div>
    <div class="field block"><span>关注方向</span>
      <div class="radios"><label><i class="sq on">&#10003;</i>渗透测试</label><label><i class="sq">&#10003;</i>安全运维</label><label><i class="sq">&#10003;</i>应急响应</label></div>
    </div>
    <div class="field block"><div class="lr"><span>期望薪资上限</span><b>11K</b></div>
      <div class="slider"><em></em></div>
    </div>
  </div>
</div>
"""

CONTACT_CSS = """
.name-card { position:relative; overflow:hidden; margin-top:12px; padding:16px; border-radius:15px;
  background:linear-gradient(140deg,#0A1830 0%,#123253 52%,#0C5C5A 100%); box-shadow:0 11px 25px rgba(10,24,48,.3); }
.nc-glow { position:absolute; width:150px; height:150px; top:-60px; right:-40px; border-radius:50%;
  background:rgba(51,214,192,.22); filter:blur(20px); }
.nc-top { position:relative; display:flex; align-items:center; }
.nc-avatar { width:48px; height:48px; border-radius:12px; display:flex; align-items:center; justify-content:center;
  font-size:21px; font-weight:700; color:#fff; background:linear-gradient(140deg,#33D6C0,#2F6BFF); flex-shrink:0; }
.nc-info { flex:1; margin-left:11px; }
.nc-info b { display:block; font-size:19px; font-weight:700; color:#fff; letter-spacing:1px; }
.nc-info span { display:block; margin-top:2px; font-size:10.5px; color:rgba(255,255,255,.65); }
.nc-tags { display:flex; margin-top:6px; }
.nc-tags .tag { height:19px; font-size:9.5px; padding:0 7px; margin-bottom:0; }
.qr { width:66px; height:66px; padding:4px; border-radius:8px; background:#fff; flex-shrink:0; }
.nc-lines { position:relative; margin-top:14px; padding-top:10px; border-top:1px solid rgba(255,255,255,.1); }
.nc-line { display:flex; align-items:center; padding:6px 0; }
.nc-line .k { width:45px; font-size:10px; color:rgba(255,255,255,.45); }
.nc-line .v { flex:1; font-size:12.5px; color:#fff; font-family:Consolas,monospace; }
.nc-line .c { padding:2px 8px; border-radius:10px; font-size:9.5px; color:#33D6C0; border:1px solid rgba(51,214,192,.4); }
.form { margin-top:12px; padding:16px; }
.f-title { margin-bottom:4px; font-size:15px; font-weight:600; color:#0B1B34; }
.field { display:flex; align-items:center; justify-content:space-between; padding:11px 0; border-bottom:1px solid #F1F4FA; }
.field.block { flex-direction:column; align-items:stretch; }
.field > span { font-size:12px; color:#5A6B85; }
.field em { font-style:normal; font-size:12.5px; color:#14213A; }
.ph { color:#B3BCCC !important; }
.radios { display:flex; margin-top:7px; gap:14px; }
.radios label { display:flex; align-items:center; font-size:11.5px; color:#3D4E6B; }
.radios i { width:15px; height:15px; border-radius:50%; border:1px solid #D5DDEA; margin-right:4px;
  display:flex; align-items:center; justify-content:center; font-style:normal; font-size:10px; }
.radios i.on:not(.sq) { background:#0F9E8A; border-color:#0F9E8A; box-shadow:inset 0 0 0 3px #fff; }
.radios i.sq { border-radius:4px; }
.radios i.sq.on { background:#0F9E8A; border-color:#0F9E8A; color:#fff; }
.lr { display:flex; align-items:baseline; justify-content:space-between; }
.lr span { font-size:12px; color:#5A6B85; }
.lr b { font-size:13px; font-weight:600; color:#0F9E8A; font-family:Consolas,monospace; }
.slider { position:relative; margin:12px 2px 4px; height:18px; }
.slider::before { content:''; position:absolute; left:0; right:0; top:7px; height:3px; border-radius:2px; background:#0F9E8A; }
.slider em { position:absolute; right:0; top:1px; width:16px; height:16px; border-radius:50%; background:#fff;
  border:1px solid #D5DDEA; box-shadow:0 1px 4px rgba(0,0,0,.18); }
"""
