/**
 * 影片数据源（本地 Mock 数据）
 * ------------------------------------------------------------------
 * 说明：正式项目中该文件应替换为 wx.request 拉取的接口数据，
 * 视频地址需在小程序管理后台「开发设置 - 服务器域名」中配置为合法域名，
 * 本地调试可在开发者工具中勾选「不校验合法域名」。
 * 每个播放源均提供备用地址，播放失败时自动切换线路。
 */

const SOURCE = {
  sintel: 'https://media.w3.org/2010/05/sintel/trailer.mp4',
  bunny: 'https://media.w3.org/2010/05/bunny/trailer.mp4',
  bunnyFull: 'https://media.w3.org/2010/05/bunny/movie.mp4',
  movie300: 'https://media.w3.org/2010/05/video/movie_300.mp4',
  w3c: 'https://www.w3schools.com/html/mov_bbb.mp4'
}

/** 快速构造一集 */
function episode(id, title, main, backup) {
  return { id, title, url: SOURCE[main], backup: SOURCE[backup] }
}

/** 快速构造剧集列表 */
function series(prefix, count, titles, main, backup) {
  const list = []
  for (let i = 0; i < count; i++) {
    list.push(episode(`${prefix}ep${i + 1}`, titles[i] || `第${i + 1}集`, main, backup))
  }
  return list
}

const VIDEOS = [
  {
    id: 'v001',
    title: '星际回响',
    subtitle: '当信号穿过三百年，人类终于听见了回声',
    cover: '/images/covers/c01.jpg',
    category: 'movie',
    categoryName: '电影',
    tags: ['科幻', '冒险'],
    score: 9.4,
    year: 2024,
    region: '中国大陆',
    duration: 7080,
    views: 1286000,
    likes: 52400,
    badge: '年度科幻巨制',
    desc:
      '深空监听站的值班员在一次例行扫描中捕捉到一段重复信号，信号的编码方式与人类七十年前发射的第一颗卫星完全一致。' +
      '为了确认信号的来源，一支由天体物理学家、语言学家与退役宇航员组成的队伍踏上远征，而他们要在旅程尽头面对的，是一段被刻意隐藏的历史。',
    episodes: [
      episode('v001ep1', '正片', 'sintel', 'bunny'),
      episode('v001ep2', '预告片', 'bunny', 'sintel'),
      episode('v001ep3', '幕后特辑', 'movie300', 'w3c')
    ]
  },
  {
    id: 'v002',
    title: '山谷里的信号',
    subtitle: '一座即将关闭的广播站，和最后一位守台人',
    cover: '/images/covers/c02.jpg',
    category: 'movie',
    categoryName: '电影',
    tags: ['剧情', '人文'],
    score: 8.8,
    year: 2023,
    region: '中国大陆',
    duration: 6240,
    views: 764000,
    likes: 23100,
    badge: '口碑佳作',
    desc:
      '在山谷深处的老广播站里，守台人老周已经独自工作了二十七年。当撤站通知下达，他决定在最后一个月里，把过去二十七年收到的点播信件一封一封念完。',
    episodes: [episode('v002ep1', '正片', 'bunny', 'sintel')]
  },
  {
    id: 'v003',
    title: '城市漫游者',
    subtitle: '第一季 · 六个城市，六种活法',
    cover: '/images/covers/c03.jpg',
    category: 'series',
    categoryName: '剧集',
    tags: ['都市', '群像'],
    score: 9.1,
    year: 2024,
    region: '中国大陆',
    duration: 2700,
    views: 2150000,
    likes: 88600,
    badge: '热播剧集',
    desc:
      '六个陌生人在同一座城市里以不同的方式生活：凌晨四点的早餐摊主、白天写代码夜里跑单的程序员、把天台改造成花园的退休教师。' +
      '他们的轨迹在某个雨夜交汇，从此彼此的生活都被改写了一点点。',
    episodes: series('v003', 8, ['雨夜', '天台', '早班', '迷路', '晚高峰', '旧照片', '除夕', '归途'], 'bunnyFull', 'movie300')
  },
  {
    id: 'v004',
    title: '极地笔记',
    subtitle: '在零下四十度，记录地球的呼吸',
    cover: '/images/covers/c04.jpg',
    category: 'doc',
    categoryName: '纪录片',
    tags: ['自然', '科学'],
    score: 9.6,
    year: 2023,
    region: '中国大陆',
    duration: 3000,
    views: 986000,
    likes: 41200,
    badge: '高分纪录片',
    desc:
      '摄制组跟随科考队在南极驻留一百二十天，用延时与微距镜头记录冰盖的移动、极光的生成以及极端环境下生命的韧性。',
    episodes: series('v004', 4, ['抵达', '冰盖', '极夜', '返航'], 'sintel', 'movie300')
  },
  {
    id: 'v005',
    title: '夏日大作战',
    subtitle: '这个夏天，我们决定不回家',
    cover: '/images/covers/c05.jpg',
    category: 'anime',
    categoryName: '动漫',
    tags: ['青春', '热血'],
    score: 8.9,
    year: 2024,
    region: '日本',
    duration: 1440,
    views: 3320000,
    likes: 152000,
    badge: '人气动画',
    desc:
      '四个高中生在暑假第一天弄丢了社团的活动室钥匙，为了不被解散，他们决定用一个夏天做出属于自己的第一部动画短片。',
    episodes: series('v005', 6, ['暑假第一天', '分镜', '第一次吵架', '通宵', '试映', '夏天结束'], 'bunny', 'bunnyFull')
  },
  {
    id: 'v006',
    title: '一分钟料理',
    subtitle: '下班后，给自己做一顿像样的饭',
    cover: '/images/covers/c06.jpg',
    category: 'short',
    categoryName: '短片',
    tags: ['生活', '美食'],
    score: 8.5,
    year: 2024,
    region: '中国大陆',
    duration: 600,
    views: 1560000,
    likes: 63400,
    badge: '下饭短片',
    desc: '每集一分钟，用最少的厨具完成一道家常菜，附完整配料表与火候提示。',
    episodes: series('v006', 5, ['番茄鸡蛋面', '葱油拌饭', '蒸蛋羹', '凉拌黄瓜', '一人食火锅'], 'movie300', 'w3c')
  },
  {
    id: 'v007',
    title: '深海之下',
    subtitle: '光照不到的地方，生命依然拥挤',
    cover: '/images/covers/c07.jpg',
    category: 'doc',
    categoryName: '纪录片',
    tags: ['自然', '探索'],
    score: 9.3,
    year: 2022,
    region: '英国',
    duration: 3300,
    views: 642000,
    likes: 27800,
    badge: '视觉盛宴',
    desc: '深潜器下潜至四千米，在完全黑暗的海域记录发光生物群落与热液喷口周围的生态系统。',
    episodes: series('v007', 3, ['下潜', '热液', '上浮'], 'sintel', 'bunny')
  },
  {
    id: 'v008',
    title: '逆光飞行',
    subtitle: '一个关于重新起飞的普通故事',
    cover: '/images/covers/c08.jpg',
    category: 'movie',
    categoryName: '电影',
    tags: ['励志', '剧情'],
    score: 8.6,
    year: 2023,
    region: '中国大陆',
    duration: 6600,
    views: 892000,
    likes: 31500,
    badge: '治愈推荐',
    desc: '因伤退役的飞行员回到家乡小镇，在一所航模兴趣班里重新找回了对天空的感觉。',
    episodes: [episode('v008ep1', '正片', 'movie300', 'sintel')]
  },
  {
    id: 'v009',
    title: '深夜食堂 · 冬至',
    subtitle: '一碗热汤，抵得过整个冬天',
    cover: '/images/covers/c09.jpg',
    category: 'series',
    categoryName: '剧集',
    tags: ['美食', '温情'],
    score: 9.0,
    year: 2023,
    region: '中国大陆',
    duration: 2400,
    views: 1180000,
    likes: 47200,
    badge: '冬日暖心',
    desc: '冬至这天，小店比平时晚关门两小时，等的是六个每年只来一次的客人。',
    episodes: series('v009', 4, ['第一碗', '第二碗', '第三碗', '最后一碗'], 'bunnyFull', 'movie300')
  },
  {
    id: 'v010',
    title: '机械之心',
    subtitle: '它学会了修复一切，除了自己',
    cover: '/images/covers/c10.jpg',
    category: 'anime',
    categoryName: '动漫',
    tags: ['科幻', '治愈'],
    score: 9.2,
    year: 2024,
    region: '日本',
    duration: 1500,
    views: 2760000,
    likes: 121000,
    badge: '新番必看',
    desc: '废土之上，一台维修机器人固执地修理着已经没有人使用的城市设施，直到遇见另一个还在运转的同类。',
    episodes: series('v010', 6, ['苏醒', '路灯', '广播', '同类', '零件', '重启'], 'bunny', 'sintel')
  },
  {
    id: 'v011',
    title: '山海之间',
    subtitle: '一条公路，串起一百种生活',
    cover: '/images/covers/c11.jpg',
    category: 'doc',
    categoryName: '纪录片',
    tags: ['人文', '旅行'],
    score: 8.7,
    year: 2022,
    region: '中国大陆',
    duration: 2880,
    views: 452000,
    likes: 18600,
    badge: '公路纪录',
    desc: '沿着一条三千公里的国道，记录沿途的村庄、集市、手艺人与他们的日常。',
    episodes: series('v011', 4, ['出发', '山', '海', '抵达'], 'movie300', 'bunny')
  },
  {
    id: 'v012',
    title: '雨夜出租车',
    subtitle: '今晚的第五位乘客，坐了很久',
    cover: '/images/covers/c12.jpg',
    category: 'short',
    categoryName: '短片',
    tags: ['悬疑', '短片'],
    score: 8.4,
    year: 2024,
    region: '中国大陆',
    duration: 780,
    views: 726000,
    likes: 29400,
    badge: '学生短片',
    desc: '凌晨两点的雨里，出租车司机载上一位不说目的地的乘客，车费表一直在跳。',
    episodes: [episode('v012ep1', '正片', 'w3c', 'movie300')]
  }
]

/** 首页分类 */
const CATEGORIES = [
  { key: 'all', name: '推荐' },
  { key: 'movie', name: '电影' },
  { key: 'series', name: '剧集' },
  { key: 'doc', name: '纪录片' },
  { key: 'anime', name: '动漫' },
  { key: 'short', name: '短片' }
]

/** 首页轮播（取评分最高的三部） */
const BANNER_IDS = ['v001', 'v004', 'v003']

function getById(id) {
  return VIDEOS.find((item) => item.id === id) || null
}

function getByCategory(category) {
  if (!category || category === 'all') return VIDEOS.slice()
  return VIDEOS.filter((item) => item.category === category)
}

function getBanners() {
  return BANNER_IDS.map(getById).filter(Boolean)
}

/** 关键词搜索：标题 / 标签 / 类型 / 地区 */
function search(keyword) {
  const key = String(keyword || '').trim().toLowerCase()
  if (!key) return []
  return VIDEOS.filter((item) => {
    const haystack = [item.title, item.subtitle, item.categoryName, item.region]
      .concat(item.tags || [])
      .join(' ')
      .toLowerCase()
    return haystack.indexOf(key) >= 0
  })
}

/** 相关推荐：同分类优先，不足时用高评分补齐 */
function getRelated(video, limit) {
  if (!video) return []
  const size = limit || 4
  const sameCategory = VIDEOS.filter((item) => item.id !== video.id && item.category === video.category)
  const others = VIDEOS.filter((item) => item.id !== video.id && item.category !== video.category).sort(
    (a, b) => b.score - a.score
  )
  return sameCategory.concat(others).slice(0, size)
}

module.exports = {
  videos: VIDEOS,
  categories: CATEGORIES,
  getById,
  getByCategory,
  getBanners,
  search,
  getRelated
}
