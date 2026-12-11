/**
 * 天气现象映射：把不同数据源的天气描述统一成内部枚举，
 * 再由枚举决定图标、配色、渐变背景。
 */

// 内部枚举
const COND = {
  sunny: 'sunny',       // 晴
  partly: 'partly',     // 多云 / 少云
  overcast: 'overcast', // 阴
  rain: 'rain',         // 小雨~中雨
  heavyRain: 'heavyrain', // 大雨/暴雨
  thunder: 'thunder',   // 雷阵雨
  snow: 'snow',         // 雪
  fog: 'fog',           // 雾
  haze: 'haze',         // 霾 / 沙尘
  wind: 'wind',         // 大风
  night: 'night'        // 夜间晴
};

/** 和风天气 icon 代码 -> 内部枚举 */
function fromQweatherIcon(code) {
  const c = parseInt(code, 10);
  if (!c) return COND.partly;
  if (c === 100 || c === 150 || c === 900 || c === 901) return COND.sunny;
  if (c >= 101 && c <= 103) return COND.partly;
  if (c >= 151 && c <= 153) return COND.night;
  if (c === 104) return COND.overcast;
  if (c === 302 || c === 303 || c === 304) return COND.thunder;
  if (c >= 300 && c <= 399) return (c === 301 || c >= 310) ? COND.heavyRain : COND.rain;
  if (c >= 400 && c <= 499) return COND.snow;
  if (c === 500 || c === 501 || c === 509 || c === 510 || c === 514 || c === 515) return COND.fog;
  if (c >= 502 && c <= 508) return COND.haze;
  if (c >= 512 && c <= 513) return COND.haze;
  return COND.partly;
}

/** 百度天气文字描述 -> 内部枚举 */
function fromText(text) {
  const t = String(text || '');
  if (t.indexOf('雷') > -1) return COND.thunder;
  if (t.indexOf('暴') > -1 && t.indexOf('雨') > -1) return COND.heavyRain;
  if (t.indexOf('大雨') > -1 || t.indexOf('中雨') > -1) return COND.heavyRain;
  if (t.indexOf('雨') > -1) return COND.rain;
  if (t.indexOf('雪') > -1) return COND.snow;
  if (t.indexOf('雾') > -1) return COND.fog;
  if (t.indexOf('霾') > -1 || t.indexOf('沙') > -1 || t.indexOf('尘') > -1) return COND.haze;
  if (t.indexOf('大风') > -1 || t.indexOf('狂风') > -1) return COND.wind;
  if (t.indexOf('阴') > -1) return COND.overcast;
  if (t.indexOf('云') > -1) return COND.partly;
  if (t.indexOf('晴') > -1) return COND.sunny;
  return COND.partly;
}

/** 枚举 -> 图标资源 */
function iconOf(cond, isNight) {
  let name = cond || COND.partly;
  // 夜间：晴与多云统一用月夜图标，避免夜里出现太阳
  if (isNight && (name === COND.sunny || name === COND.partly)) name = COND.night;
  return '/assets/icons/' + name + '.png';
}

/** 枚举 -> 页面渐变背景（白天 / 夜间两套） */
function gradientOf(cond, isNight) {
  if (isNight) {
    if (cond === COND.rain || cond === COND.heavyRain) return 'linear-gradient(170deg,#141E33 0%,#243A55 55%,#33506E 100%)';
    if (cond === COND.thunder) return 'linear-gradient(170deg,#10131F 0%,#232741 55%,#3A3F63 100%)';
    if (cond === COND.snow) return 'linear-gradient(170deg,#1A2438 0%,#31435E 60%,#4C6480 100%)';
    return 'linear-gradient(170deg,#0E1730 0%,#1B2C4E 55%,#2F4470 100%)';
  }
  switch (cond) {
    case COND.sunny:
      return 'linear-gradient(170deg,#3E8FE0 0%,#7DB9F0 45%,#FFC98A 100%)';
    case COND.partly:
      return 'linear-gradient(170deg,#4C86C6 0%,#86B3DC 55%,#D8E4F0 100%)';
    case COND.overcast:
      return 'linear-gradient(170deg,#4A5768 0%,#6E7C8E 55%,#9AA6B5 100%)';
    case COND.rain:
      return 'linear-gradient(170deg,#2C3E52 0%,#47627F 55%,#7A94AC 100%)';
    case COND.heavyRain:
      return 'linear-gradient(170deg,#1E2B3C 0%,#33475E 55%,#5B7189 100%)';
    case COND.thunder:
      return 'linear-gradient(170deg,#1B2033 0%,#2E3550 55%,#4A4F73 100%)';
    case COND.snow:
      return 'linear-gradient(170deg,#6E8AA8 0%,#A9C0D6 55%,#E6EEF6 100%)';
    case COND.fog:
      return 'linear-gradient(170deg,#5C6672 0%,#8A939E 55%,#C2C9D0 100%)';
    case COND.haze:
      return 'linear-gradient(170deg,#8A7A63 0%,#AFA089 55%,#D8CEBC 100%)';
    case COND.wind:
      return 'linear-gradient(170deg,#3F5A72 0%,#6C8899 55%,#AFC2CC 100%)';
    default:
      return 'linear-gradient(170deg,#4C86C6 0%,#86B3DC 55%,#D8E4F0 100%)';
  }
}

/** 空气质量等级 -> 颜色 */
function aqiColor(aqi) {
  const v = parseInt(aqi, 10);
  if (isNaN(v)) return '#9AA6B5';
  if (v <= 50) return '#6FD08C';
  if (v <= 100) return '#F5C453';
  if (v <= 150) return '#F59853';
  if (v <= 200) return '#EF6B6B';
  if (v <= 300) return '#B87BE0';
  return '#A33A3A';
}

/** 风力等级描述 -> 简短文案 */
function windText(dir, scale) {
  if (!dir && !scale) return '微风';
  return (dir || '') + ' ' + (scale || '') + '级';
}

/** 生活指数：名称 -> 图标字符（用文字徽标，避免额外图片资源） */
const INDEX_BADGE = {
  '穿衣': '穿', '紫外线': '晒', '洗车': '车', '运动': '动',
  '感冒': '感', '钓鱼': '钓', '旅游': '游', '花粉过敏': '花',
  '空调开启': '空', '晾晒': '晾', '交通': '交', '防晒': '防'
};

function badgeOf(name) {
  if (INDEX_BADGE[name]) return INDEX_BADGE[name];
  return name ? name.substr(0, 1) : '指';
}

/* ------------------ Open-Meteo 使用的 WMO 天气代码 ------------------ */

const WMO_MAP = {
  0: { cond: COND.sunny, text: '晴' },
  1: { cond: COND.partly, text: '少云' },
  2: { cond: COND.partly, text: '多云' },
  3: { cond: COND.overcast, text: '阴' },
  45: { cond: COND.fog, text: '雾' },
  48: { cond: COND.fog, text: '雾凇' },
  51: { cond: COND.rain, text: '毛毛雨' },
  53: { cond: COND.rain, text: '毛毛雨' },
  55: { cond: COND.rain, text: '浓毛毛雨' },
  56: { cond: COND.rain, text: '冻毛毛雨' },
  57: { cond: COND.rain, text: '冻毛毛雨' },
  61: { cond: COND.rain, text: '小雨' },
  63: { cond: COND.rain, text: '中雨' },
  65: { cond: COND.heavyRain, text: '大雨' },
  66: { cond: COND.heavyRain, text: '冻雨' },
  67: { cond: COND.heavyRain, text: '强冻雨' },
  71: { cond: COND.snow, text: '小雪' },
  73: { cond: COND.snow, text: '中雪' },
  75: { cond: COND.snow, text: '大雪' },
  77: { cond: COND.snow, text: '米雪' },
  80: { cond: COND.rain, text: '阵雨' },
  81: { cond: COND.rain, text: '中阵雨' },
  82: { cond: COND.heavyRain, text: '强阵雨' },
  85: { cond: COND.snow, text: '阵雪' },
  86: { cond: COND.snow, text: '强阵雪' },
  95: { cond: COND.thunder, text: '雷阵雨' },
  96: { cond: COND.thunder, text: '雷阵雨伴冰雹' },
  99: { cond: COND.thunder, text: '强雷雨伴冰雹' }
};

/** WMO 天气代码 -> 内部枚举 */
function fromWmo(code) {
  const it = WMO_MAP[parseInt(code, 10)];
  return it ? it.cond : COND.partly;
}

/** WMO 天气代码 -> 中文描述 */
function wmoText(code) {
  const it = WMO_MAP[parseInt(code, 10)];
  return it ? it.text : '多云';
}

const WIND_DIRS = ['北风', '东北风', '东风', '东南风', '南风', '西南风', '西风', '西北风'];

/** 风向角度 -> 中文方位（8 方位） */
function windDirName(deg) {
  const d = parseFloat(deg);
  if (isNaN(d)) return '';
  const i = Math.round((((d % 360) + 360) % 360) / 45) % 8;
  return WIND_DIRS[i];
}

/** 风速（km/h）-> 蒲福风力等级 0-12 */
function windScaleOf(kmh) {
  const v = parseFloat(kmh);
  if (isNaN(v)) return '';
  const table = [1, 6, 12, 20, 29, 39, 50, 62, 75, 89, 103, 118];
  let level = 0;
  for (let i = 0; i < table.length; i++) {
    if (v >= table[i]) level = i + 1;
  }
  return String(level);
}

/* ------------------ 空气质量（按 HJ 633—2012 计算 AQI） ------------------ */

const IAQI_BP = [0, 50, 100, 150, 200, 300, 400, 500];
const BP_PM25 = [0, 35, 75, 115, 150, 250, 350, 500];
const BP_PM10 = [0, 50, 150, 250, 350, 420, 500, 600];
const BP_O3 = [0, 100, 160, 215, 265, 800];

/** 单项污染物分指数：分段线性插值 */
function iaqiOf(conc, bp) {
  const v = parseFloat(conc);
  if (isNaN(v)) return NaN;
  for (let i = 1; i < bp.length; i++) {
    if (v <= bp[i]) {
      const lo = bp[i - 1];
      const hi = bp[i];
      return Math.round((IAQI_BP[i] - IAQI_BP[i - 1]) / (hi - lo) * (v - lo) + IAQI_BP[i - 1]);
    }
  }
  return 500;
}

/** AQI 数值 -> 等级文字 */
function aqiCategory(v) {
  const n = parseInt(v, 10);
  if (isNaN(n)) return '--';
  if (n <= 50) return '优';
  if (n <= 100) return '良';
  if (n <= 150) return '轻度污染';
  if (n <= 200) return '中度污染';
  if (n <= 300) return '重度污染';
  return '严重污染';
}

/**
 * 由污染物浓度计算 AQI（取各项分指数最大值）
 * @param {number} pm25 PM2.5 浓度 μg/m³
 * @param {number} pm10 PM10 浓度 μg/m³
 * @param {number} o3 臭氧浓度 μg/m³
 */
function cnAqi(pm25, pm10, o3) {
  const items = [];
  if (!isNaN(iaqiOf(pm25, BP_PM25))) items.push({ key: 'PM2.5', v: iaqiOf(pm25, BP_PM25) });
  if (!isNaN(iaqiOf(pm10, BP_PM10))) items.push({ key: 'PM10', v: iaqiOf(pm10, BP_PM10) });
  if (!isNaN(iaqiOf(o3, BP_O3))) items.push({ key: 'O₃', v: iaqiOf(o3, BP_O3) });
  if (!items.length) return { value: NaN, category: '--', primary: '' };
  items.sort(function (a, b) { return b.v - a.v; });
  const value = Math.min(items[0].v, 500);
  return { value: value, category: aqiCategory(value), primary: value > 50 ? items[0].key : '' };
}

module.exports = {
  COND: COND,
  fromQweatherIcon: fromQweatherIcon,
  fromText: fromText,
  fromWmo: fromWmo,
  wmoText: wmoText,
  windDirName: windDirName,
  windScaleOf: windScaleOf,
  cnAqi: cnAqi,
  aqiCategory: aqiCategory,
  iconOf: iconOf,
  gradientOf: gradientOf,
  aqiColor: aqiColor,
  windText: windText,
  badgeOf: badgeOf
};

