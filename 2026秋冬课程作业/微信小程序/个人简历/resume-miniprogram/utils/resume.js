/**
 * 简历数据源：全站唯一数据出口
 * 页面只读取本文件，后期换人只需改这里，不必改动页面逻辑
 */
const profile = {
  name: '苏某某',
  initial: '苏',
  gender: '男',
  age: 21,
  phone: '138****0000',
  email: '202428******@zut.edu.cn',
  intent: '网络 / 系统安全',
  salary: '6-11K',
  city: '北京',
  school: '中原工学院',
  major: '网络空间安全',
  degree: '本科',
  eduPeriod: '2024 - 2028',
  tagline: '严谨细致 · 擅长问题排查 · 团队协作良好',
  motto: '在靶场里验证，在报告里沉淀。'
};

const stats = [
  { value: '20%', unit: '', label: '专业排名' },
  { value: '3', unit: '个月', label: '安全实习' },
  { value: '100', unit: '+', label: '测试数据' }
];

const highlights = [
  {
    kicker: '实习 · 2026.06 - 2026.09',
    title: '渗透测试岗，沉淀 100+ 条测试数据',
    desc: '宁波敷朴安全技术有限公司实习，负责目标信息收集与资产梳理，完成端口、服务与技术栈探测。'
  },
  {
    kicker: '实践 · DVWA / Pikachu 靶场',
    title: 'OWASP Top10 漏洞复现与验证',
    desc: '使用 Nmap、Burp Suite 开展信息搜集、漏洞扫描与验证，独立输出渗透测试报告。'
  },
  {
    kicker: '学业 · 网络空间安全',
    title: '专业排名前 20%',
    desc: '主修计算机网络、网络信息安全、数据结构，持续跟进最新攻防漏洞技术。'
  }
];

const shortcuts = [
  { glyph: '学', label: '教育背景', desc: '中原工学院', url: '/pages/experience/experience?tab=0', theme: 'blue' },
  { glyph: '攻', label: '实习经历', desc: '渗透测试', url: '/pages/experience/experience?tab=1', theme: 'teal' },
  { glyph: '能', label: '技能面板', desc: '六维能力', url: '/pages/skills/skills', theme: 'indigo' },
  { glyph: '联', label: '联系我', desc: '随时沟通', url: '/pages/contact/contact', theme: 'amber' }
];

const education = {
  school: '中原工学院',
  major: '网络空间安全',
  degree: '本科',
  period: '2024 - 2028',
  rank: '专业排名前 20%',
  courses: ['计算机网络', '网络信息安全', '数据结构'],
  points: [
    'Web 安全靶场实操：在 DVWA、Pikachu 靶场练习 OWASP Top10 漏洞复现，运用 Nmap、Burp Suite 开展信息搜集、漏洞扫描验证，记录漏洞复现步骤，整理测试文档。',
    '专业课程实践：完成计算机网络、Web 安全课程实验，掌握 TCP/IP、HTTP 协议基础；使用 Python、SQL 完成脚本练习，具备代码阅读能力。',
    '安全社群学习：持续关注网络安全最新漏洞与攻防技术，整理学习笔记，参与小组技术交流，具备良好文档整理与团队协作能力。'
  ]
};

const internship = {
  company: '宁波敷朴安全技术有限公司',
  role: '渗透测试',
  period: '2026.06 - 2026.09',
  tags: ['Web 渗透', '资产梳理', '报告输出'],
  points: [
    '协助团队对 Web 应用及系统开展渗透测试，负责目标信息收集与资产梳理，完成端口、服务及技术栈探测，整理测试数据 100+ 条。',
    '使用 Nmap、Burp Suite 等工具执行漏洞扫描，对 SQL 注入、XSS、越权等漏洞进行验证与复现，输出漏洞详情及影响评估。',
    '独立编写渗透测试报告，规范记录测试过程与漏洞复现步骤。'
  ]
};

const club = {
  org: '网络空间安全学院青年志愿者服务总队',
  role: '部长',
  period: '2024.11 - 至今',
  tags: ['部门协调', '档案管理', '活动执行'],
  points: [
    '负责各部门协调运营，管理支队资料，做好建档工作。',
    '负责支队活动所需物资的购买与借用，保障活动落地。',
    '负责各类会议组织，并完成各位成员的日常化考核。'
  ]
};

const certificates = [
  { name: '大学英语六级', code: 'CET-6', desc: '可阅读英文安全资料，完成基础文档翻译与邮件沟通' },
  { name: '普通话二级甲等', code: 'PSC 2A', desc: '表达清晰，可承担培训宣讲与对外沟通' },
  { name: '大学英语四级', code: 'CET-4', desc: '已通过，具备英文技术文档阅读基础' }
];

/* 六维能力（0-100 自评），用于雷达图 */
const radar = {
  labels: ['渗透测试', '漏洞挖掘', '流量分析', '脚本编程', '报告输出', '协作沟通'],
  values: [88, 82, 78, 75, 86, 90]
};

/* 技能熟练度（0-100 自评） */
const skills = [
  { name: 'Burp Suite', score: 90, core: true, group: '工具' },
  { name: 'Nmap', score: 88, core: true, group: '工具' },
  { name: 'Metasploit', score: 78, core: true, group: '工具' },
  { name: 'Python 脚本', score: 75, core: true, group: '编程' },
  { name: 'SQL 基础', score: 72, core: false, group: '编程' },
  { name: 'TCP/IP · HTTP', score: 80, core: true, group: '协议' },
  { name: 'OWASP Top10', score: 85, core: true, group: '协议' }
];

/* 工作台工具清单 */
const toolkit = [
  { name: 'Burp Suite', desc: '抓包改包 / 重放' },
  { name: 'Nmap', desc: '端口与服务探测' },
  { name: 'Metasploit', desc: '漏洞利用验证' },
  { name: 'OWASP Top10', desc: '漏洞原理与防护' },
  { name: 'Python', desc: '辅助脚本编写' },
  { name: 'SQL', desc: '注入类漏洞验证' }
];

module.exports = {
  profile,
  stats,
  highlights,
  shortcuts,
  education,
  internship,
  club,
  certificates,
  radar,
  skills,
  toolkit
};
