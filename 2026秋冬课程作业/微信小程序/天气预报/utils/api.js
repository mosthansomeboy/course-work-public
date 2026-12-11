/**
 * 数据访问层
 * -------------------------------------------------
 * · 统一封装 wx.request，做超时、状态码、业务码校验
 * · 三个数据源分别适配成同一份数据结构：
 *     Open-Meteo（免密钥，真实数据）→ 和风天气 → 百度天气 → 内置演示数据
 * · 请求失败自动降级，串行尝试；结果落地缓存 10 分钟
 */
const config = require('./config');
const weather = require('./weather');
const indices = require('./indices');
const util = require('./util');
const mock = require('./mock');

/* ------------------------- 基础请求 ------------------------- */

function request(url) {
  return new Promise(function (resolve, reject) {
    wx.request({
      url: url,
      method: 'GET',
      timeout: config.timeout,
      success: function (res) {
        if (res.statusCode !== 200) {
          reject(new Error('HTTP ' + res.statusCode));
          return;
        }
        resolve(res.data);
      },
      fail: function (err) {
        reject(new Error(err && err.errMsg ? err.errMsg : '网络请求失败'));
      }
    });
  });
}

/** 和风的 location 参数：优先用城市 ID，其次用经纬度 */
function qLocation(city) {
  if (city.qid) return city.qid;
  return city.lon + ',' + city.lat;
}

/* ------------------------- 和风天气 ------------------------- */

function fetchQweather(city) {
  const key = config.qweather.key;
  if (!key) return Promise.reject(new Error('未配置和风 KEY'));
  const host = config.qweather.host;
  const loc = qLocation(city);
  const q = '?location=' + encodeURIComponent(loc) + '&key=' + key + '&lang=zh';

  return Promise.all([
    request(host + '/v7/weather/now' + q),
    request(host + '/v7/weather/24h' + q),
    request(host + '/v7/weather/7d' + q),
    request(host + '/v7/air/now' + q).catch(function () { return null; }),
    request(host + '/v7/indices/1d' + q + '&type=0').catch(function () { return null; })
  ]).then(function (list) {
    const now = list[0];
    const h24 = list[1];
    const d7 = list[2];
    [now, h24, d7].forEach(function (res) {
      if (!res || res.code !== '200') {
        throw new Error('和风接口返回异常：' + (res && res.code));
      }
    });
    return normalizeQweather(city, now, h24, d7, list[3], list[4]);
  });
}

function normalizeQweather(city, nowRes, h24Res, d7Res, airRes, idxRes) {
  const n = nowRes.now || {};
  const cond = weather.fromQweatherIcon(n.icon);
  const isNight = (parseInt(n.icon, 10) >= 150 && parseInt(n.icon, 10) < 200) ||
    (parseInt(n.icon, 10) >= 1000);

  // 逐时
  const hourly = (h24Res.hourly || []).map(function (h, i) {
    const c = weather.fromQweatherIcon(h.icon);
    const hh = (h.fxTime || '').slice(11, 13);
    return {
      time: i === 0 ? '现在' : hh + ':00',
      temp: parseInt(h.temp, 10),
      cond: c,
      icon: weather.iconOf(c, false),
      pop: parseInt(h.pop, 10) || 0
    };
  });

  // 7 天
  const daily = (d7Res.daily || []).map(function (d) {
    const cDay = weather.fromQweatherIcon(d.iconDay);
    return {
      date: d.fxDate,
      dateLabel: util.dayLabel(d.fxDate),
      shortDate: util.shortDate(d.fxDate),
      week: util.weekday(d.fxDate),
      tempMax: parseInt(d.tempMax, 10),
      tempMin: parseInt(d.tempMin, 10),
      condDay: cDay,
      textDay: d.textDay,
      iconDay: weather.iconOf(cDay, false),
      iconNight: weather.iconOf(weather.fromQweatherIcon(d.iconNight), true),
      pop: parseInt(d.precip, 10) > 0 ? 60 : 0,
      sunrise: d.sunrise || '--',
      sunset: d.sunset || '--',
      uvIndex: d.uvIndex || '--',
      humidity: d.humidity || '--',
      windDir: d.windDirDay || '',
      windScale: d.windScaleDay || ''
    };
  });
  fillBar(daily);

  // 空气质量（含颗粒物浓度，用于卡片详情）
  let aqi = '--';
  let aqiCategory = '--';
  let pm25 = '--';
  let pm10 = '--';
  let primary = '';
  if (airRes && airRes.code === '200' && airRes.now) {
    aqi = airRes.now.aqi || '--';
    aqiCategory = airRes.now.category || '--';
    pm25 = airRes.now.pm2p5 || '--';
    pm10 = airRes.now.pm10 || '--';
    primary = airRes.now.primary || '';
  }

  // 生活指数：接口未返回时按观测值本地推导
  const idxList = [];
  if (idxRes && idxRes.code === '200') {
    (idxRes.daily || []).slice(0, 8).forEach(function (it) {
      idxList.push({
        name: it.name,
        category: it.category,
        text: it.text,
        badge: weather.badgeOf(it.name)
      });
    });
  }
  const today = daily[0] || {};
  const indicesList = idxList.length ? idxList : indices.build({
    feelsLike: parseInt(n.feelsLike, 10),
    temp: parseInt(n.temp, 10),
    humidity: n.humidity,
    cond: cond,
    uv: (d7Res.daily && d7Res.daily[0] && d7Res.daily[0].uvIndex),
    popMax: today.pop,
    tempMax: today.tempMax,
    tempMin: today.tempMin,
    windScale: n.windScale,
    vis: n.vis,
    aqi: aqi
  });

  return {
    source: 'qweather',
    sourceLabel: '和风天气',
    city: { name: city.name, adm: city.adm || '', qid: city.qid || '', lat: city.lat, lon: city.lon },
    now: {
      temp: parseInt(n.temp, 10),
      feelsLike: parseInt(n.feelsLike, 10),
      text: n.text,
      cond: cond,
      icon: weather.iconOf(cond, isNight),
      windDir: n.windDir,
      windScale: n.windScale,
      humidity: n.humidity,
      pressure: n.pressure,
      vis: n.vis,
      precip: n.precip,
      cloud: n.cloud,
      obsTime: (n.obsTime || '').slice(11, 16),
      aqi: aqi,
      aqiCategory: aqiCategory,
      aqiColor: weather.aqiColor(aqi),
      pm25: pm25,
      pm10: pm10,
      o3: '--',
      primary: primary
    },
    hourly: hourly,
    daily: daily,
    indices: indicesList,
    bg: weather.gradientOf(cond, isNight),
    updateTime: util.parseTime(new Date()).time,
    updatedAt: Date.now()
  };
}

/* ------------------------- 百度天气 ------------------------- */

function fetchBaidu(city) {
  const ak = config.baidu.ak;
  if (!ak) return Promise.reject(new Error('未配置百度 AK'));
  const url = config.baidu.host + '/weather/v1/?location=' + city.lon + ',' + city.lat +
    '&coordtype=wgs84&data_type=all&ak=' + ak;

  return request(url).then(function (res) {
    if (!res || res.status !== 0) {
      throw new Error('百度接口返回异常：' + (res && res.status));
    }
    return normalizeBaidu(city, res.result);
  });
}

function normalizeBaidu(city, r) {
  const n = (r && r.now) || {};
  const cond = weather.fromText(n.text);
  const isNight = new Date().getHours() < 6 || new Date().getHours() >= 19;

  // 逐时：百度 forecast_hours 约 24 条
  const hours = (r && r.forecast_hours) || [];
  const hourly = hours.slice(0, 24).map(function (h, i) {
    const c = weather.fromText(h.wc);
    return {
      time: i === 0 ? '现在' : (h.data_time || '').slice(11, 16),
      temp: parseInt(h.temp, 10),
      cond: c,
      icon: weather.iconOf(c, false),
      pop: 0
    };
  });

  // 7 天
  const daily = ((r && r.forecasts) || []).map(function (d) {
    const cDay = weather.fromText(d.wc_day);
    return {
      date: d.date,
      dateLabel: util.dayLabel(d.date),
      shortDate: util.shortDate(d.date),
      week: util.weekday(d.date),
      tempMax: parseInt(d.high, 10),
      tempMin: parseInt(d.low, 10),
      condDay: cDay,
      textDay: d.wc_day,
      iconDay: weather.iconOf(cDay, false),
      iconNight: weather.iconOf(weather.fromText(d.wc_night), true),
      pop: 0,
      sunrise: '--',
      sunset: '--',
      uvIndex: '--',
      humidity: '--',
      windDir: d.wind_dir_day || '',
      windScale: String(d.wind_class_day || '').replace('级', '')
    };
  });
  fillBar(daily);

  // 生活指数：接口返回不足时按观测值补齐
  const idxList = ((r && r.indexes) || []).map(function (it) {
    const name = String(it.name || '').replace('指数', '');
    return { name: name, category: it.category, text: it.text, badge: weather.badgeOf(name) };
  });
  const today = daily[0] || {};
  const indicesList = idxList.length ? idxList : indices.build({
    feelsLike: parseInt(n.feels_like, 10),
    temp: parseInt(n.temp, 10),
    humidity: n.rh,
    cond: cond,
    uv: undefined,
    popMax: today.pop,
    tempMax: today.tempMax,
    tempMin: today.tempMin,
    windScale: String(n.wind_class || '').replace('级', ''),
    vis: n.vis,
    aqi: n.aqi
  });

  return {
    source: 'baidu',
    sourceLabel: '百度天气',
    city: { name: (r.location && r.location.city) || city.name, adm: (r.location && r.location.province) || city.adm, qid: city.qid || '', lat: city.lat, lon: city.lon },
    now: {
      temp: parseInt(n.temp, 10),
      feelsLike: parseInt(n.feels_like, 10),
      text: n.text,
      cond: cond,
      icon: weather.iconOf(cond, isNight),
      windDir: n.wind_dir,
      windScale: String(n.wind_class || '').replace('级', ''),
      humidity: n.rh,
      pressure: '--',
      vis: n.vis,
      precip: n.prec_1h,
      cloud: n.clouds,
      obsTime: util.parseTime(new Date()).time,
      aqi: n.aqi,
      aqiCategory: n.aqi_category,
      aqiColor: weather.aqiColor(n.aqi),
      pm25: n.pm25 || '--',
      pm10: '--',
      o3: '--',
      primary: ''
    },
    hourly: hourly,
    daily: daily,
    indices: indicesList,
    bg: weather.gradientOf(cond, isNight),
    updateTime: util.parseTime(new Date()).time,
    updatedAt: Date.now()
  };
}

/* ------------------------- Open-Meteo（免密钥） ------------------------- */

/**
 * Open-Meteo 不需要密钥，靠经纬度取数，返回 WMO 天气代码、逐小时温度与降水概率、
 * 7 天最高最低温、日出日落、紫外线，另有独立域名提供 PM2.5 / PM10 / 臭氧。
 */
function omForecastUrl(city) {
  return config.openmeteo.host + '/v1/forecast' +
    '?latitude=' + city.lat + '&longitude=' + city.lon +
    '&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m,is_day' +
    '&hourly=temperature_2m,weather_code,precipitation_probability,visibility' +
    '&daily=weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,uv_index_max,precipitation_probability_max,wind_speed_10m_max,wind_direction_10m_dominant' +
    '&timezone=Asia%2FShanghai&forecast_days=7&wind_speed_unit=kmh';
}

function omAirUrl(city) {
  return config.openmeteo.airHost + '/v1/air-quality' +
    '?latitude=' + city.lat + '&longitude=' + city.lon +
    '&current=pm2_5,pm10,ozone&timezone=Asia%2FShanghai';
}

function fetchOpenMeteo(city) {
  if (!config.openmeteo.enabled) return Promise.reject(new Error('未启用 Open-Meteo'));

  return Promise.all([
    request(omForecastUrl(city)),
    // 空气质量属于增强信息，失败不影响主流程
    request(omAirUrl(city)).catch(function () { return null; })
  ]).then(function (list) {
    const res = list[0];
    if (!res || !res.current) throw new Error('Open-Meteo 返回异常');
    return normalizeOpenMeteo(city, res, list[1]);
  });
}

function normalizeOpenMeteo(city, res, airRes) {
  const c = res.current;
  const cond = weather.fromWmo(c.weather_code);
  const isNight = Number(c.is_day) === 0;

  // 逐时：从“当前小时”开始截取 24 条
  const hourlyAll = (res.hourly && res.hourly.time) || [];
  const curHourKey = String(c.time || '').slice(0, 13); // 2026-12-10T17
  let start = 0;
  for (let i = 0; i < hourlyAll.length; i++) {
    if (hourlyAll[i].indexOf(curHourKey) === 0) { start = i; break; }
  }
  const hTemp = (res.hourly && res.hourly.temperature_2m) || [];
  const hCode = (res.hourly && res.hourly.weather_code) || [];
  const hPop = (res.hourly && res.hourly.precipitation_probability) || [];
  const hVis = (res.hourly && res.hourly.visibility) || [];

  // 昼夜判定优先用当日真实日出日落，缺失时退回 6:00 / 19:00 的经验值
  const dSun = res.daily || {};
  const sunMap = {};
  (dSun.time || []).forEach(function (day, i) {
    const rise = String((dSun.sunrise || [])[i] || '').slice(11, 16);
    const set = String((dSun.sunset || [])[i] || '').slice(11, 16);
    sunMap[day] = { rise: rise, set: set };
  });
  function nightAt(iso) {
    const day = iso.slice(0, 10);
    const hm = iso.slice(11, 16);
    const s = sunMap[day];
    if (s && s.rise && s.set) return hm < s.rise || hm >= s.set;
    const hour = parseInt(iso.slice(11, 13), 10);
    return hour < 6 || hour >= 19;
  }

  const hourly = [];
  for (let i = 0; i < 24 && start + i < hourlyAll.length; i++) {
    const k = start + i;
    const hc = weather.fromWmo(hCode[k]);
    const hour = parseInt(hourlyAll[k].slice(11, 13), 10);
    hourly.push({
      time: i === 0 ? '现在' : util.pad(hour) + ':00',
      temp: Math.round(hTemp[k]),
      cond: hc,
      icon: weather.iconOf(hc, nightAt(hourlyAll[k])),
      pop: Math.round(hPop[k] || 0)
    });
  }
  // 实况是 15 分钟插值，逐小时是整点值：首格用实况对齐，避免“现在”与顶部温度不一致
  if (hourly.length) {
    hourly[0].temp = Math.round(c.temperature_2m);
    hourly[0].cond = cond;
    hourly[0].icon = weather.iconOf(cond, isNight);
  }

  // 7 天
  const d = res.daily || {};
  const daily = (d.time || []).map(function (day, i) {
    const code = (d.weather_code || [])[i];
    const cDay = weather.fromWmo(code);
    return {
      date: day,
      dateLabel: util.dayLabel(day),
      shortDate: util.shortDate(day),
      week: util.weekday(day),
      tempMax: Math.round((d.temperature_2m_max || [])[i]),
      tempMin: Math.round((d.temperature_2m_min || [])[i]),
      condDay: cDay,
      textDay: weather.wmoText(code),
      iconDay: weather.iconOf(cDay, false),
      iconNight: weather.iconOf(cDay === weather.COND.sunny ? weather.COND.night : cDay, true),
      pop: Math.round((d.precipitation_probability_max || [])[i] || 0),
      sunrise: String((d.sunrise || [])[i] || '').slice(11, 16) || '--',
      sunset: String((d.sunset || [])[i] || '').slice(11, 16) || '--',
      uvIndex: (d.uv_index_max || [])[i] === undefined ? '--' : String(Math.round(d.uv_index_max[i])),
      humidity: '--',
      windDir: weather.windDirName((d.wind_direction_10m_dominant || [])[i]),
      windScale: weather.windScaleOf((d.wind_speed_10m_max || [])[i])
    };
  });
  fillBar(daily);

  // 空气质量：由 PM2.5 / PM10 / 臭氧按国标计算 AQI
  const air = (airRes && airRes.current) || {};
  const cn = weather.cnAqi(air.pm2_5, air.pm10, air.ozone);
  const aqiValue = isNaN(cn.value) ? '--' : cn.value;
  const aqiCategory = isNaN(cn.value) ? '--' : cn.category;

  const visKm = hVis[start] === undefined ? '--' : (Math.round(hVis[start] / 100) / 10);
  const windScale = weather.windScaleOf(c.wind_speed_10m);
  const today = daily[0] || {};

  return {
    source: 'openmeteo',
    sourceLabel: 'Open-Meteo',
    city: { name: city.name, adm: city.adm || '', qid: city.qid || '', lat: city.lat, lon: city.lon },
    now: {
      temp: Math.round(c.temperature_2m),
      feelsLike: Math.round(c.apparent_temperature),
      text: weather.wmoText(c.weather_code),
      cond: cond,
      icon: weather.iconOf(cond, isNight),
      windDir: weather.windDirName(c.wind_direction_10m),
      windScale: windScale,
      humidity: Math.round(c.relative_humidity_2m),
      pressure: Math.round(c.pressure_msl),
      vis: visKm,
      precip: c.precipitation,
      cloud: Math.round(c.cloud_cover),
      obsTime: String(c.time || '').slice(11, 16),
      aqi: aqiValue,
      aqiCategory: aqiCategory,
      aqiColor: weather.aqiColor(aqiValue),
      pm25: air.pm2_5,
      pm10: air.pm10,
      o3: air.ozone,
      primary: cn.primary
    },
    hourly: hourly,
    daily: daily,
    indices: indices.build({
      feelsLike: Math.round(c.apparent_temperature),
      temp: Math.round(c.temperature_2m),
      humidity: Math.round(c.relative_humidity_2m),
      cond: cond,
      uv: (d.uv_index_max || [])[0],
      popMax: today.pop,
      tempMax: today.tempMax,
      tempMin: today.tempMin,
      windScale: windScale,
      vis: visKm,
      aqi: aqiValue
    }),
    bg: weather.gradientOf(cond, isNight),
    updateTime: util.parseTime(new Date()).time,
    updatedAt: Date.now()
  };
}

/* ------------------------- 公共处理 ------------------------- */

/** 计算 7 天温度条的相对位置（0-100） */
function fillBar(daily) {
  if (!daily.length) return;
  const maxAll = Math.max.apply(null, daily.map(function (d) { return d.tempMax; }));
  const minAll = Math.min.apply(null, daily.map(function (d) { return d.tempMin; }));
  const range = Math.max(maxAll - minAll, 1);
  daily.forEach(function (d) {
    const width = Math.max(Math.round((d.tempMax - d.tempMin) / range * 100), 8);
    const left = Math.round((d.tempMin - minAll) / range * 100);
    d.barLeft = Math.min(left, 100 - width);
    d.barWidth = width;
  });
}

/* ------------------------- 对外接口 ------------------------- */

/**
 * 获取天气
 * @param {Object} city 城市对象 { name, adm, qid, lat, lon }
 * @param {Object} opts { force: 跳过缓存, source: 'auto' | 'qweather' | 'baidu' | 'openmeteo' | 'demo' }
 * @returns {Promise<Object>} 归一化后的天气数据
 */
function getWeather(city, opts) {
  opts = opts || {};
  const source = opts.source || 'auto';
  const cacheKey = 'weather_' + source + '_' + (city.qid || (city.lat + ',' + city.lon));

  if (!opts.force) {
    const cached = util.getCache(cacheKey, config.cacheTTL);
    if (cached) return Promise.resolve(cached);
  }

  if (source === 'demo') {
    const data = mock.buildMock(city);
    util.setCache(cacheKey, data);
    return Promise.resolve(data);
  }

  // 按顺序尝试数据源：Open-Meteo 免密钥，放最后兜底；配置了密钥则优先用和风 / 百度
  const queue = [];
  if (source === 'qweather') {
    queue.push(fetchQweather);
  } else if (source === 'baidu') {
    queue.push(fetchBaidu);
  } else if (source === 'openmeteo') {
    queue.push(fetchOpenMeteo);
  } else {
    if (config.qweather.enabled && config.qweather.key) queue.push(fetchQweather);
    if (config.baidu.enabled && config.baidu.ak) queue.push(fetchBaidu);
    if (config.openmeteo.enabled) queue.push(fetchOpenMeteo);
  }

  function step(i) {
    if (i >= queue.length) {
      // 没有可用密钥，或全部数据源均失败：返回演示数据
      const data = mock.buildMock(city);
      if (queue.length) data.fallback = true; // 有密钥但请求失败，标记为降级
      return data;
    }
    return queue[i](city).then(function (data) {
      util.setCache(cacheKey, data);
      return data;
    }).catch(function (err) {
      console.warn('[weather] ' + (queue[i].name || 'source') + ' 失败：', err.message);
      return step(i + 1);
    });
  }

  return Promise.resolve().then(function () { return step(0); });
}

/* ------------------------- 城市检索 ------------------------- */

// 内置城市库：无网络或无密钥时仍可搜索、切换城市
const CITY_POOL = [
  { name: '北京', adm: '北京', qid: '101010100', lat: 39.9042, lon: 116.4074, pinyin: 'beijing' },
  { name: '上海', adm: '上海', qid: '101020100', lat: 31.2304, lon: 121.4737, pinyin: 'shanghai' },
  { name: '广州', adm: '广东', qid: '101280101', lat: 23.1291, lon: 113.2644, pinyin: 'guangzhou' },
  { name: '深圳', adm: '广东', qid: '101280601', lat: 22.5431, lon: 114.0579, pinyin: 'shenzhen' },
  { name: '天津', adm: '天津', qid: '101030100', lat: 39.0842, lon: 117.2009, pinyin: 'tianjin' },
  { name: '重庆', adm: '重庆', qid: '101040100', lat: 29.5630, lon: 106.5516, pinyin: 'chongqing' },
  { name: '杭州', adm: '浙江', qid: '101210101', lat: 30.2741, lon: 120.1551, pinyin: 'hangzhou' },
  { name: '南京', adm: '江苏', qid: '101190101', lat: 32.0603, lon: 118.7969, pinyin: 'nanjing' },
  { name: '武汉', adm: '湖北', qid: '101200101', lat: 30.5928, lon: 114.3055, pinyin: 'wuhan' },
  { name: '成都', adm: '四川', qid: '101270101', lat: 30.5728, lon: 104.0668, pinyin: 'chengdu' },
  { name: '西安', adm: '陕西', qid: '101110101', lat: 34.3416, lon: 108.9398, pinyin: 'xian' },
  { name: '郑州', adm: '河南', qid: '101180101', lat: 34.7466, lon: 113.6253, pinyin: 'zhengzhou' },
  { name: '长沙', adm: '湖南', qid: '101250101', lat: 28.2282, lon: 112.9388, pinyin: 'changsha' },
  { name: '沈阳', adm: '辽宁', qid: '101070101', lat: 41.8057, lon: 123.4315, pinyin: 'shenyang' },
  { name: '哈尔滨', adm: '黑龙江', qid: '101050101', lat: 45.8038, lon: 126.5349, pinyin: 'haerbin' },
  { name: '长春', adm: '吉林', qid: '101060101', lat: 43.8171, lon: 125.3235, pinyin: 'changchun' },
  { name: '济南', adm: '山东', qid: '101120101', lat: 36.6512, lon: 117.1201, pinyin: 'jinan' },
  { name: '青岛', adm: '山东', qid: '101120201', lat: 36.0671, lon: 120.3826, pinyin: 'qingdao' },
  { name: '大连', adm: '辽宁', qid: '101070201', lat: 38.9140, lon: 121.6147, pinyin: 'dalian' },
  { name: '厦门', adm: '福建', qid: '101230201', lat: 24.4798, lon: 118.0894, pinyin: 'xiamen' },
  { name: '福州', adm: '福建', qid: '101230101', lat: 26.0745, lon: 119.2965, pinyin: 'fuzhou' },
  { name: '南昌', adm: '江西', qid: '101240101', lat: 28.6820, lon: 115.8579, pinyin: 'nanchang' },
  { name: '合肥', adm: '安徽', qid: '101220101', lat: 31.8206, lon: 117.2272, pinyin: 'hefei' },
  { name: '石家庄', adm: '河北', qid: '101090101', lat: 38.0428, lon: 114.5149, pinyin: 'shijiazhuang' },
  { name: '太原', adm: '山西', qid: '101100101', lat: 37.8706, lon: 112.5489, pinyin: 'taiyuan' },
  { name: '呼和浩特', adm: '内蒙古', qid: '101080101', lat: 40.8424, lon: 111.7490, pinyin: 'huhehaote' },
  { name: '兰州', adm: '甘肃', qid: '101160101', lat: 36.0611, lon: 103.8343, pinyin: 'lanzhou' },
  { name: '西宁', adm: '青海', qid: '101150101', lat: 36.6171, lon: 101.7782, pinyin: 'xining' },
  { name: '银川', adm: '宁夏', qid: '101170101', lat: 38.4872, lon: 106.2309, pinyin: 'yinchuan' },
  { name: '乌鲁木齐', adm: '新疆', qid: '101130101', lat: 43.8256, lon: 87.6168, pinyin: 'wulumuqi' },
  { name: '拉萨', adm: '西藏', qid: '101140101', lat: 29.6520, lon: 91.1721, pinyin: 'lasa' },
  { name: '昆明', adm: '云南', qid: '101290101', lat: 25.0389, lon: 102.7183, pinyin: 'kunming' },
  { name: '贵阳', adm: '贵州', qid: '101260101', lat: 26.6470, lon: 106.6302, pinyin: 'guiyang' },
  { name: '南宁', adm: '广西', qid: '101300101', lat: 22.8170, lon: 108.3665, pinyin: 'nanning' },
  { name: '海口', adm: '海南', qid: '101310101', lat: 20.0444, lon: 110.1999, pinyin: 'haikou' },
  { name: '三亚', adm: '海南', qid: '101310201', lat: 18.2528, lon: 109.5119, pinyin: 'sanya' },
  { name: '苏州', adm: '江苏', qid: '101190401', lat: 31.2989, lon: 120.5853, pinyin: 'suzhou' },
  { name: '无锡', adm: '江苏', qid: '101190201', lat: 31.4912, lon: 120.3119, pinyin: 'wuxi' },
  { name: '宁波', adm: '浙江', qid: '101210401', lat: 29.8683, lon: 121.5440, pinyin: 'ningbo' },
  { name: '温州', adm: '浙江', qid: '101210701', lat: 27.9944, lon: 120.6750, pinyin: 'wenzhou' },
  { name: '佛山', adm: '广东', qid: '101280800', lat: 23.0218, lon: 113.1220, pinyin: 'foshan' },
  { name: '东莞', adm: '广东', qid: '101281601', lat: 23.0207, lon: 113.7518, pinyin: 'dongguan' },
  { name: '珠海', adm: '广东', qid: '101280701', lat: 22.2707, lon: 113.5767, pinyin: 'zhuhai' },
  { name: '洛阳', adm: '河南', qid: '101180901', lat: 34.6197, lon: 112.4540, pinyin: 'luoyang' },
  { name: '开封', adm: '河南', qid: '101180801', lat: 34.7971, lon: 114.3076, pinyin: 'kaifeng' },
  { name: '新乡', adm: '河南', qid: '101180301', lat: 35.3030, lon: 113.9268, pinyin: 'xinxiang' },
  { name: '南阳', adm: '河南', qid: '101180701', lat: 32.9908, lon: 112.5283, pinyin: 'nanyang' },
  { name: '烟台', adm: '山东', qid: '101120501', lat: 37.4638, lon: 121.4479, pinyin: 'yantai' },
  { name: '桂林', adm: '广西', qid: '101300501', lat: 25.2736, lon: 110.2900, pinyin: 'guilin' },
  { name: '丽江', adm: '云南', qid: '101291401', lat: 26.8721, lon: 100.2299, pinyin: 'lijiang' },
  { name: '徐州', adm: '江苏', qid: '101190801', lat: 34.2058, lon: 117.2841, pinyin: 'xuzhou' },
  // 河南全部地市（qid 留空时接口改用经纬度查询，不影响取数）
  { name: '平顶山', adm: '河南', qid: '', lat: 33.7663, lon: 113.1928, pinyin: 'pingdingshan' },
  { name: '安阳', adm: '河南', qid: '', lat: 36.0997, lon: 114.3931, pinyin: 'anyang' },
  { name: '鹤壁', adm: '河南', qid: '', lat: 35.7482, lon: 114.2952, pinyin: 'hebi' },
  { name: '焦作', adm: '河南', qid: '', lat: 35.2159, lon: 113.2418, pinyin: 'jiaozuo' },
  { name: '濮阳', adm: '河南', qid: '', lat: 35.7615, lon: 115.0292, pinyin: 'puyang' },
  { name: '许昌', adm: '河南', qid: '', lat: 34.0357, lon: 113.8526, pinyin: 'xuchang' },
  { name: '漯河', adm: '河南', qid: '', lat: 33.5815, lon: 114.0165, pinyin: 'luohe' },
  { name: '三门峡', adm: '河南', qid: '', lat: 34.7733, lon: 111.2003, pinyin: 'sanmenxia' },
  { name: '商丘', adm: '河南', qid: '', lat: 34.4144, lon: 115.6563, pinyin: 'shangqiu' },
  { name: '信阳', adm: '河南', qid: '', lat: 32.1470, lon: 114.0913, pinyin: 'xinyang' },
  { name: '周口', adm: '河南', qid: '', lat: 33.6250, lon: 114.6969, pinyin: 'zhoukou' },
  { name: '驻马店', adm: '河南', qid: '', lat: 33.0114, lon: 114.0223, pinyin: 'zhumadian' },
  { name: '济源', adm: '河南', qid: '', lat: 35.0903, lon: 112.5900, pinyin: 'jiyuan' },
  // 其他常用地市
  { name: '保定', adm: '河北', qid: '', lat: 38.8671, lon: 115.4845, pinyin: 'baoding' },
  { name: '唐山', adm: '河北', qid: '', lat: 39.6304, lon: 118.1804, pinyin: 'tangshan' },
  { name: '廊坊', adm: '河北', qid: '', lat: 39.5379, lon: 116.6835, pinyin: 'langfang' },
  { name: '秦皇岛', adm: '河北', qid: '', lat: 39.9354, lon: 119.6005, pinyin: 'qinhuangdao' },
  { name: '邯郸', adm: '河北', qid: '', lat: 36.6255, lon: 114.5391, pinyin: 'handan' },
  { name: '大同', adm: '山西', qid: '', lat: 40.0768, lon: 113.3001, pinyin: 'datong' },
  { name: '包头', adm: '内蒙古', qid: '', lat: 40.6577, lon: 109.8403, pinyin: 'baotou' },
  { name: '襄阳', adm: '湖北', qid: '', lat: 32.0090, lon: 112.1220, pinyin: 'xiangyang' },
  { name: '宜昌', adm: '湖北', qid: '', lat: 30.6919, lon: 111.2865, pinyin: 'yichang' },
  { name: '惠州', adm: '广东', qid: '', lat: 23.1115, lon: 114.4162, pinyin: 'huizhou' },
  { name: '中山', adm: '广东', qid: '', lat: 22.5176, lon: 113.3926, pinyin: 'zhongshan' },
  { name: '汕头', adm: '广东', qid: '', lat: 23.3535, lon: 116.6822, pinyin: 'shantou' },
  { name: '湛江', adm: '广东', qid: '', lat: 21.2707, lon: 110.3594, pinyin: 'zhanjiang' },
  { name: '柳州', adm: '广西', qid: '', lat: 24.3146, lon: 109.4281, pinyin: 'liuzhou' },
  { name: '绵阳', adm: '四川', qid: '', lat: 31.4675, lon: 104.6796, pinyin: 'mianyang' },
  { name: '遵义', adm: '贵州', qid: '', lat: 27.7256, lon: 106.9273, pinyin: 'zunyi' },
  { name: '大理', adm: '云南', qid: '', lat: 25.6065, lon: 100.2676, pinyin: 'dali' },
  { name: '咸阳', adm: '陕西', qid: '', lat: 34.3299, lon: 108.7092, pinyin: 'xianyang' },
  { name: '宝鸡', adm: '陕西', qid: '', lat: 34.3610, lon: 107.2372, pinyin: 'baoji' },
  { name: '延安', adm: '陕西', qid: '', lat: 36.5853, lon: 109.4898, pinyin: 'yanan' },
  { name: '天水', adm: '甘肃', qid: '', lat: 34.5809, lon: 105.7249, pinyin: 'tianshui' },
  { name: '喀什', adm: '新疆', qid: '', lat: 39.4704, lon: 75.9898, pinyin: 'kashi' }
];

/** 本地城市匹配（支持中文、拼音、省份） */
function searchLocal(keyword) {
  const k = String(keyword || '').trim().toLowerCase();
  if (!k) return CITY_POOL.slice(0, 12);
  return CITY_POOL.filter(function (c) {
    return c.name.indexOf(k) > -1 || c.pinyin.indexOf(k) > -1 || c.adm.indexOf(k) > -1;
  }).slice(0, 20);
}

/**
 * 内置城市库之外的城市：用 Open-Meteo 地理编码兜底（免密钥，可搜境外城市）
 * @returns {Promise<Array>} 结果可能为空
 */
function searchGeocoding(keyword) {
  const url = config.openmeteo.geoHost + '/v1/search?name=' + encodeURIComponent(keyword) +
    '&count=10&language=zh&format=json';
  return request(url).then(function (res) {
    const list = (res && res.results) || [];
    return list.filter(function (it) {
      return it && it.name && it.latitude !== undefined && it.longitude !== undefined;
    }).map(function (it) {
      return {
        name: it.name,
        adm: [it.admin1, it.country].filter(Boolean).join(' '),
        qid: '',
        lat: parseFloat(it.latitude),
        lon: parseFloat(it.longitude)
      };
    });
  }).catch(function () {
    return [];
  });
}

/**
 * 城市搜索
 * 1. 和风 GeoAPI（覆盖全国区县，需密钥）
 * 2. 内置城市库（中文、拼音、省份匹配）
 * 3. Open-Meteo 地理编码（内置库没有的城市，含境外城市）
 * @returns {Promise<Array>} [{ name, adm, qid, lat, lon }]
 */
function searchCity(keyword) {
  const key = config.qweather.key;
  const k = String(keyword || '').trim();
  if (!k) return Promise.resolve(searchLocal(''));

  if (key) {
    const url = config.qweather.geoHost + '/v2/city/lookup?location=' + encodeURIComponent(k) +
      '&range=cn&number=20&lang=zh&key=' + key;
    return request(url).then(function (res) {
      if (!res || res.code !== '200' || !res.location) throw new Error('城市检索失败');
      return res.location.map(function (it) {
        return {
          name: it.name,
          adm: [it.adm1, it.adm2].filter(Boolean).join(' '),
          qid: it.id,
          lat: parseFloat(it.lat),
          lon: parseFloat(it.lon)
        };
      });
    }).catch(function () {
      return searchLocal(k);
    });
  }

  const local = searchLocal(k);
  if (local.length) return Promise.resolve(local);

  // 内置城市库没有匹配项时，再走地理编码
  return searchGeocoding(k);
}

/** 经纬度反查城市（用于定位） */
function cityByLocation(lat, lon) {
  const key = config.qweather.key;
  if (!key) {
    // 无密钥：就近匹配内置城市库
    let best = CITY_POOL[0];
    let min = Number.MAX_VALUE;
    CITY_POOL.forEach(function (c) {
      const d = Math.pow(c.lat - lat, 2) + Math.pow(c.lon - lon, 2);
      if (d < min) { min = d; best = c; }
    });
    return Promise.resolve({ name: best.name, adm: best.adm, qid: best.qid, lat: lat, lon: lon });
  }
  const url = config.qweather.geoHost + '/v2/city/lookup?location=' + lon + ',' + lat +
    '&range=cn&number=1&lang=zh&key=' + key;
  return request(url).then(function (res) {
    if (!res || res.code !== '200' || !res.location || !res.location.length) {
      throw new Error('定位失败');
    }
    const it = res.location[0];
    return { name: it.name, adm: [it.adm1, it.adm2].filter(Boolean).join(' '), qid: it.id, lat: lat, lon: lon };
  });
}

module.exports = {
  getWeather: getWeather,
  searchCity: searchCity,
  cityByLocation: cityByLocation,
  CITY_POOL: CITY_POOL
};
