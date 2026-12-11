/**
 * 内置演示数据
 * -------------------------------------------------
 * 作用：断网、接口全部失败时仍能完整展示界面。
 * 数据由「月份 + 城市纬度/经度 + 城市名哈希」推导，同一城市同一小时内稳定，
 * 不同城市的气温、天气、空气质量各不相同，避免所有城市长得一模一样。
 */
const weather = require('./weather');
const indices = require('./indices');
const util = require('./util');

// 季节基准温度（按月份，对应北纬 34.7° 的郑州）
const MONTH_BASE = [-2, 2, 9, 17, 23, 27, 29, 28, 23, 16, 8, 1];

// 逐时温度曲线系数（0-23 点）
const HOUR_CURVE = [-4.2, -4.6, -5, -5.2, -4.8, -4, -3, -1.6, -0.4, 0.8, 1.8, 2.6,
  3.2, 3.4, 3, 2.2, 1.2, 0.4, -0.4, -1.4, -2.2, -3, -3.6, -4];

// 几种天气组合，用城市名哈希选择，让不同城市有不同天气
const PATTERNS = [
  [weather.COND.sunny, weather.COND.sunny, weather.COND.partly, weather.COND.partly,
    weather.COND.overcast, weather.COND.partly, weather.COND.sunny],
  [weather.COND.partly, weather.COND.partly, weather.COND.overcast, weather.COND.rain,
    weather.COND.overcast, weather.COND.partly, weather.COND.sunny],
  [weather.COND.overcast, weather.COND.rain, weather.COND.heavyRain, weather.COND.rain,
    weather.COND.overcast, weather.COND.partly, weather.COND.partly],
  [weather.COND.sunny, weather.COND.partly, weather.COND.sunny, weather.COND.partly,
    weather.COND.sunny, weather.COND.partly, weather.COND.overcast],
  [weather.COND.fog, weather.COND.haze, weather.COND.overcast, weather.COND.partly,
    weather.COND.partly, weather.COND.sunny, weather.COND.sunny]
];

const TEXT_OF = {
  sunny: '晴', partly: '多云', overcast: '阴', rain: '小雨', heavyrain: '大雨',
  thunder: '雷阵雨', snow: '小雪', fog: '雾', haze: '霾', wind: '大风', night: '晴'
};

function textOf(cond) {
  return TEXT_OF[cond] || '多云';
}

function seedOf(str) {
  let h = 7;
  const s = String(str || 'city');
  for (let i = 0; i < s.length; i++) {
    h = (h * 131 + s.charCodeAt(i)) % 99991;
  }
  return h;
}

/** 城市气候修正：纬度越高越冷，越靠东略暖，同纬度城市用哈希制造差异 */
function profileOf(city) {
  const lat = parseFloat(city.lat);
  const lon = parseFloat(city.lon);
  const seed = seedOf(city.name);
  return {
    latAdj: (34.75 - (isNaN(lat) ? 34.75 : lat)) * 0.62,
    lonAdj: ((isNaN(lon) ? 113.6 : lon) - 113.6) * 0.05,
    jitter: (seed % 7) - 3,
    seed: seed
  };
}

function condOfHour(h, base) {
  if (h >= 6 && h < 10) return weather.COND.partly;
  if (h >= 10 && h < 16) return base === weather.COND.overcast ? weather.COND.overcast : weather.COND.sunny;
  if (h >= 16 && h < 18) return weather.COND.partly;
  return weather.COND.night;
}

function buildMock(city) {
  const now = new Date();
  const p = profileOf(city);
  const month = now.getMonth();
  const base = MONTH_BASE[month] + p.latAdj + p.lonAdj + p.jitter;
  const hour = now.getHours();
  const nowTemp = Math.round(base + HOUR_CURVE[hour]);
  const isNight = hour < 6 || hour >= 19;

  const pattern = PATTERNS[p.seed % PATTERNS.length];
  const todayCond = pattern[0];
  const cond = hour < 6 || hour >= 19 ? condOfHour(hour, todayCond) : todayCond;

  // ---- 逐时（未来 24 小时） ----
  const hourly = [];
  for (let i = 0; i < 24; i++) {
    const t = new Date(now.getTime() + i * 3600 * 1000);
    const h = t.getHours();
    const c = i === 0 ? cond : condOfHour(h, todayCond);
    hourly.push({
      time: i === 0 ? '现在' : util.pad(h) + ':00',
      temp: Math.round(base + HOUR_CURVE[h] + (i > 12 ? 0.6 : 0)),
      cond: c,
      icon: weather.iconOf(c, h < 6 || h >= 19),
      pop: (c === weather.COND.rain || c === weather.COND.thunder) ? 60 : (c === weather.COND.heavyRain ? 85 : 0)
    });
  }

  // ---- 7 天 ----
  const daily = [];
  for (let i = 0; i < 7; i++) {
    const d = new Date(now.getTime() + i * 86400000);
    const dateStr = util.parseTime(d).date;
    const cDay = i === 0 ? todayCond : pattern[i];
    const max = Math.round(base + 3.4 - i * 0.6 + (i % 3) * (p.seed % 2 ? 1 : -1));
    const min = Math.round(base - 5.2 + i * 0.4 - (i % 2));
    daily.push({
      date: dateStr,
      dateLabel: i === 0 ? '今天' : util.dayLabel(dateStr),
      shortDate: util.shortDate(dateStr),
      week: util.weekday(dateStr),
      tempMax: max,
      tempMin: min,
      condDay: cDay,
      textDay: textOf(cDay),
      iconDay: weather.iconOf(cDay, false),
      iconNight: weather.iconOf(cDay === weather.COND.sunny ? weather.COND.night : cDay, true),
      pop: cDay === weather.COND.rain ? 60 : (cDay === weather.COND.heavyRain ? 85 : 15),
      sunrise: '07:' + util.pad(10 + (p.seed % 12)),
      sunset: '17:' + util.pad(10 + (p.seed % 20)),
      uvIndex: String(1 + (p.seed % 5)),
      humidity: String(35 + (p.seed % 40)),
      windDir: weather.windDirName(45 + (p.seed % 270)),
      windScale: String(1 + (p.seed % 4))
    });
  }

  // 温度条：把 7 天的温度映射到 0-100 的相对位置
  const maxAll = Math.max.apply(null, daily.map(function (d) { return d.tempMax; }));
  const minAll = Math.min.apply(null, daily.map(function (d) { return d.tempMin; }));
  const range = Math.max(maxAll - minAll, 1);
  daily.forEach(function (d) {
    const left = Math.round((d.tempMin - minAll) / range * 100);
    const width = Math.max(Math.round((d.tempMax - d.tempMin) / range * 100), 8);
    d.barLeft = Math.min(left, 100 - width);
    d.barWidth = width;
  });

  const aqi = 42 + (p.seed % 110);
  const today = daily[0];

  return {
    source: 'demo',
    sourceLabel: '演示数据（离线）',
    city: { name: city.name, adm: city.adm || '', qid: city.qid || '', lat: city.lat, lon: city.lon },
    now: {
      temp: nowTemp,
      feelsLike: nowTemp - 1,
      text: textOf(cond),
      cond: cond,
      icon: weather.iconOf(cond, isNight),
      windDir: today.windDir,
      windScale: today.windScale,
      humidity: today.humidity,
      pressure: String(1005 + (p.seed % 20)),
      vis: String(8 + (p.seed % 15)),
      precip: cond === weather.COND.rain ? '0.6' : '0.0',
      cloud: String(10 + (p.seed % 70)),
      obsTime: util.parseTime(now).time,
      aqi: aqi,
      aqiCategory: weather.aqiCategory(aqi),
      aqiColor: weather.aqiColor(aqi),
      pm25: 12 + (p.seed % 60),
      pm10: 20 + (p.seed % 80),
      o3: '--',
      primary: aqi > 100 ? 'PM2.5' : ''
    },
    hourly: hourly,
    daily: daily,
    indices: indices.build({
      feelsLike: nowTemp - 1,
      temp: nowTemp,
      humidity: today.humidity,
      cond: cond,
      uv: today.uvIndex,
      popMax: today.pop,
      tempMax: today.tempMax,
      tempMin: today.tempMin,
      windScale: today.windScale,
      vis: today.vis || 10,
      aqi: aqi
    }),
    bg: weather.gradientOf(cond, isNight),
    updateTime: util.parseTime(now).time,
    updatedAt: Date.now()
  };
}

module.exports = { buildMock: buildMock };
