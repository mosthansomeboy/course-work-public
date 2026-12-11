/**
 * 视图模型：把接口返回的原始数据整理成页面直接可渲染的结构
 * 页面与离屏渲染共用这一份逻辑，保证「看到的」和「截到的」一致
 */
const util = require('./util');
const weather = require('./weather');

/** 数值兜底，避免出现 undefined / null */
function safe(val, unit) {
  if (val === undefined || val === null || val === '' || val === '--') return '--';
  return val + (unit || '');
}

/** 浓度值：保留整数，非数字返回空串 */
function conc(val) {
  const n = parseFloat(val);
  return isNaN(n) ? '' : String(Math.round(n));
}

/** 根据当前天气生成一句出行提示 */
function buildTip(data) {
  const cond = data.now && data.now.cond;
  const today = (data.daily && data.daily[0]) || {};
  if (cond === weather.COND.rain || cond === weather.COND.heavyRain || cond === weather.COND.thunder) {
    return '有降雨，出门记得带伞';
  }
  if (cond === weather.COND.snow) return '有降雪，注意路面湿滑';
  if (cond === weather.COND.haze) return '空气质量一般，敏感人群减少户外活动';
  if (cond === weather.COND.fog) return '能见度较低，出行注意安全';
  const diff = (today.tempMax || 0) - (today.tempMin || 0);
  if (diff >= 10) return '昼夜温差 ' + diff + '°，注意增减衣物';
  return '天气不错，适合外出活动';
}

/** 'HH:MM' -> 当日分钟数 */
function toMinutes(str) {
  const m = String(str || '').match(/(\d{1,2}):(\d{2})/);
  if (!m) return null;
  return parseInt(m[1], 10) * 60 + parseInt(m[2], 10);
}

/** 日出日落：进度条位置 + 白昼时长 */
function buildSun(data) {
  const today = (data.daily && data.daily[0]) || {};
  const rise = toMinutes(today.sunrise);
  const set = toMinutes(today.sunset);
  if (rise === null || set === null || set <= rise) return { show: false };

  const now = new Date();
  const cur = now.getHours() * 60 + now.getMinutes();
  const len = set - rise;
  const percent = Math.min(Math.max((cur - rise) / len * 100, 0), 100).toFixed(1);
  const hh = Math.floor(len / 60);
  const mm = len % 60;

  let status = '距离日落还有 ' + (set - cur) + ' 分钟';
  if (cur < rise) status = '距离日出还有 ' + (rise - cur) + ' 分钟';
  else if (cur > set) status = '今日已日落';

  return {
    show: true,
    rise: today.sunrise,
    set: today.sunset,
    percent: percent,
    duration: hh + ' 小时 ' + (mm ? mm + ' 分' : ''),
    status: status
  };
}

/** 天气提醒：从降水、大风、高低温、空气质量、紫外线里挑最要紧的一条 */
function buildAlert(data) {
  const now = data.now || {};
  const today = (data.daily && data.daily[0]) || {};
  const list = [];
  const pop = parseInt(today.pop, 10) || 0;
  const aqiValue = parseInt(now.aqi, 10);

  if (pop >= 60) list.push('未来 24 小时降水概率 ' + pop + '%，出门带伞');
  if (parseInt(now.windScale, 10) >= 6) list.push('风力 ' + now.windScale + ' 级，注意防风');
  if (today.tempMax >= 35) list.push('最高 ' + today.tempMax + '°，注意防暑降温');
  if (today.tempMin <= -8) list.push('最低 ' + today.tempMin + '°，注意防寒保暖');
  if (!isNaN(aqiValue) && aqiValue >= 150) list.push('空气质量' + (now.aqiCategory || '较差') + '，减少户外活动');
  if (parseFloat(today.uvIndex) >= 8) list.push('紫外线强，外出注意防晒');

  return { show: list.length > 0, text: list[0] || '' };
}

/**
 * @param {Object} data 接口归一化数据
 * @returns {Object} 视图数据
 */
function build(data) {
  const now = data.now || {};
  const daily = data.daily || [];
  const today = daily[0] || {};

  // 空气质量
  const aqiValue = parseInt(now.aqi, 10);
  const hasAqi = !isNaN(aqiValue);
  const detail = [];
  if (conc(now.pm25)) detail.push({ k: 'PM2.5', v: conc(now.pm25) });
  if (conc(now.pm10)) detail.push({ k: 'PM10', v: conc(now.pm10) });
  if (conc(now.o3)) detail.push({ k: 'O₃', v: conc(now.o3) });
  if (now.primary) detail.push({ k: '首要污染物', v: now.primary });

  const aqi = {
    value: hasAqi ? aqiValue : '--',
    category: now.aqiCategory || '--',
    color: weather.aqiColor(aqiValue),
    percent: hasAqi ? Math.min(Math.max(aqiValue / 300 * 100, 2), 98).toFixed(1) : 0,
    sub: hasAqi ? 'AQI 指数，数值越低空气越好' : '暂无空气质量数据',
    time: now.obsTime ? now.obsTime + ' 发布' : '',
    detail: detail,
    hasDetail: detail.length > 0
  };

  // 详细指标（两行四列）
  const metrics = [
    { label: '体感温度', value: safe(now.feelsLike, '°'), extra: '实际 ' + safe(now.temp, '°') },
    { label: '相对湿度', value: safe(now.humidity, '%'), extra: '云量 ' + safe(now.cloud, '%') },
    { label: '风力风向', value: safe(now.windScale, '级'), extra: now.windDir || '—' },
    { label: '能见度', value: safe(now.vis, 'km'), extra: '气压 ' + safe(now.pressure, 'hPa') },
    { label: '降水量', value: safe(now.precip, 'mm'), extra: '过去 1 小时' },
    { label: '日出日落', value: today.sunrise || '--', extra: '日落 ' + (today.sunset || '--') },
    { label: '紫外线', value: today.uvIndex || '--', extra: '指数越高越强' },
    { label: '观测时间', value: now.obsTime || '--', extra: '每小时更新' }
  ];

  // 逐时：补充降水概率文案
  const hourly = (data.hourly || []).map(function (h) {
    return {
      time: h.time,
      temp: h.temp,
      icon: h.icon,
      popText: h.pop > 0 ? h.pop + '%' : ''
    };
  });

  // 多日：补充降水概率与风力文案
  const days = daily.map(function (d) {
    return Object.assign({}, d, {
      popText: d.pop > 0 ? '降水 ' + d.pop + '%' : '',
      windText: d.windDir ? d.windDir + ' ' + (d.windScale || '') + '级' : ''
    });
  });

  return {
    bg: data.bg,
    city: { name: data.city.name, adm: data.city.adm || '' },
    now: {
      temp: now.temp === undefined ? '--' : now.temp,
      text: now.text || '—',
      feelsLike: now.feelsLike === undefined ? '--' : now.feelsLike,
      icon: now.icon
    },
    high: today.tempMax === undefined ? '--' : today.tempMax,
    low: today.tempMin === undefined ? '--' : today.tempMin,
    hourly: hourly,
    daily: days,
    sun: buildSun(data),
    alert: buildAlert(data),
    indices: data.indices || [],
    metrics: metrics,
    hasAqi: hasAqi,
    aqi: aqi,
    sourceLabel: data.fallback ? data.sourceLabel + '（接口异常，已降级）' : data.sourceLabel,
    updateText: util.parseTime(new Date()).time + ' 更新',
    tipText: buildTip(data)
  };
}

module.exports = { build: build, safe: safe };
