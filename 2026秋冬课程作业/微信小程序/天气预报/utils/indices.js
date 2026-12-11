/**
 * 生活指数
 * -------------------------------------------------
 * 和风 / 百度接口自带指数时直接用接口结果；Open-Meteo 与演示数据没有指数，
 * 这里按气温、风、降水概率、紫外线、空气质量等观测值本地推导，
 * 保证首页九宫格在任何数据源下都完整。
 */
const weather = require('./weather');

/** 数值兜底 */
function num(v, def) {
  const n = parseFloat(v);
  return isNaN(n) ? def : n;
}

/** 穿衣 */
function dress(feelsLike) {
  const t = num(feelsLike, 20);
  if (t <= -10) return ['寒冷', '建议穿羽绒服、厚毛衣，外出戴帽子手套。'];
  if (t <= 0) return ['寒冷', '建议穿羽绒服、棉衣加毛衣，注意防风保暖。'];
  if (t <= 8) return ['较冷', '建议穿厚外套、大衣或羽绒服，早晚加衣。'];
  if (t <= 16) return ['较舒适', '建议穿薄外套、风衣或针织衫。'];
  if (t <= 23) return ['舒适', '建议穿长袖衬衫、单裤等服装。'];
  if (t <= 28) return ['热', '建议穿短袖、薄裙等清凉夏装。'];
  return ['炎热', '建议穿轻薄透气衣物，避免长时间户外活动。'];
}

/** 紫外线 */
function uv(uvIndex) {
  const v = num(uvIndex, -1);
  if (v < 0) return ['中等', '外出建议涂擦 SPF15 左右防晒霜。'];
  if (v <= 2) return ['最弱', '紫外线较弱，无需特别防护。'];
  if (v <= 5) return ['弱', '涂擦 SPF15 防晒霜即可长时间户外。'];
  if (v <= 7) return ['中等', '外出请涂 SPF20 以上防晒霜，戴遮阳帽。'];
  if (v <= 10) return ['强', '避免正午暴晒，涂 SPF30 防晒霜并补涂。'];
  return ['极强', '尽量减少中午外出，做好硬防晒。'];
}

/** 洗车 */
function carWash(popMax, cond) {
  if (popMax >= 50 || cond === weather.COND.rain || cond === weather.COND.heavyRain ||
    cond === weather.COND.snow || cond === weather.COND.thunder) {
    return ['不宜', '未来一天有降水，洗车后易被雨水和泥水弄脏。'];
  }
  if (popMax >= 30) return ['较适宜', '降水概率不高，但仍有零星降水可能。'];
  return ['适宜', '未来一天无明显降水，风力较小，适合擦洗汽车。'];
}

/** 运动 */
function sport(cond, windScale, aqi) {
  if (cond === weather.COND.thunder || cond === weather.COND.heavyRain ||
    cond === weather.COND.snow || cond === weather.COND.fog) {
    return ['不宜', '天气条件较差，建议改为室内运动。'];
  }
  if (num(aqi, 0) >= 150) return ['较不宜', '空气质量较差，剧烈运动会增加吸入量。'];
  if (num(windScale, 0) >= 6) return ['较不宜', '风力较大，户外运动注意安全。'];
  if (cond === weather.COND.rain || cond === weather.COND.haze) {
    return ['较适宜', '有轻微不利因素，建议缩短户外运动时间。'];
  }
  return ['适宜', '天气较好，适合户外运动，注意补水。'];
}

/** 感冒 */
function cold(tempMax, tempMin) {
  const diff = num(tempMax, 20) - num(tempMin, 10);
  if (num(tempMin, 10) <= 0 || diff >= 12) return ['易发', '气温低或昼夜温差大，注意保暖、勤通风。'];
  if (diff >= 8) return ['较易发', '昼夜温差较大，注意及时增减衣物。'];
  return ['少发', '气温变化平稳，感冒风险较低。'];
}

/** 晾晒 */
function dry(popMax, humidity) {
  if (popMax >= 40) return ['不太适宜', '有降水可能，晾晒需注意天气变化。'];
  if (num(humidity, 50) >= 80) return ['较适宜', '湿度偏高，衣物晾干时间会延长。'];
  if (num(humidity, 50) <= 30) return ['非常适宜', '空气干燥，衣物晾晒干得快。'];
  return ['适宜', '天气较好，适合晾晒衣物。'];
}

/** 钓鱼 */
function fishing(temp, windScale, popMax) {
  if (num(windScale, 0) >= 6) return ['不宜', '风力过大，水面波动明显，不适合垂钓。'];
  if (popMax >= 60) return ['不宜', '降水概率高，注意安全。'];
  if (num(temp, 20) < 5) return ['较不宜', '水温偏低，鱼类活动较少。'];
  return ['适宜', '风力不大、气温适宜，适合垂钓。'];
}

/** 交通 */
function traffic(vis, cond) {
  if (cond === weather.COND.fog || num(vis, 99) <= 5) return ['较差', '能见度低，驾车请减速并开启雾灯。'];
  if (cond === weather.COND.rain || cond === weather.COND.snow ||
    cond === weather.COND.heavyRain || cond === weather.COND.thunder) {
    return ['一般', '路面湿滑，注意保持车距、减速慢行。'];
  }
  return ['良好', '路面状况良好，适宜出行。'];
}

/**
 * 生成生活指数
 * @param {Object} p { feelsLike, temp, humidity, cond, uv, popMax, tempMax, tempMin, windScale, vis, aqi }
 * @returns {Array} [{ name, category, text, badge }]
 */
function build(p) {
  const o = p || {};
  const rows = [
    ['穿衣'].concat(dress(o.feelsLike === undefined ? o.temp : o.feelsLike)),
    ['紫外线'].concat(uv(o.uv)),
    ['洗车'].concat(carWash(num(o.popMax, 0), o.cond)),
    ['运动'].concat(sport(o.cond, o.windScale, o.aqi)),
    ['感冒'].concat(cold(o.tempMax, o.tempMin)),
    ['晾晒'].concat(dry(num(o.popMax, 0), o.humidity)),
    ['钓鱼'].concat(fishing(o.temp, o.windScale, num(o.popMax, 0))),
    ['交通'].concat(traffic(o.vis, o.cond))
  ];
  return rows.map(function (r) {
    return { name: r[0], category: r[1], text: r[2], badge: weather.badgeOf(r[0]) };
  });
}

module.exports = { build: build };
