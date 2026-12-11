/**
 * 全局配置：接口地址与密钥
 * -------------------------------------------------
 * 1. 和风天气：https://dev.qweather.com/  控制台 -> 项目管理 -> 创建项目 -> 获取 KEY
 * 2. 百度地图开放平台：https://lbsyun.baidu.com/  应用管理 -> 创建应用（勾选“天气”服务）-> 获取 AK
 * 注意：密钥属于敏感信息，正式项目应放在自建服务端，由服务端代理请求后下发数据。
 */
module.exports = {
  // 和风天气
  qweather: {
    enabled: true,
    key: '',                             // ← 填入你的和风 KEY
    host: 'https://devapi.qweather.com', // 免费订阅用 devapi；标准/高级订阅用 api
    geoHost: 'https://geoapi.qweather.com'
  },

  // 百度天气（Web 服务 API v1）
  baidu: {
    enabled: true,
    ak: '',                              // ← 填入你的百度 AK
    host: 'https://api.map.baidu.com'
  },

  /**
   * Open-Meteo：免密钥的真实气象数据源（ECMWF / ICON 等模式数据）
   * 作用：不申请任何密钥也能看到真实的逐小时与 7 天预报，
   *       同时作为和风、百度都失败时的第二道兜底。
   * 注意：真机预览需把 api.open-meteo.com 与 air-quality-api.open-meteo.com 加入 request 合法域名。
   */
  openmeteo: {
    enabled: true,
    host: 'https://api.open-meteo.com',
    airHost: 'https://air-quality-api.open-meteo.com',
    geoHost: 'https://geocoding-api.open-meteo.com'
  },

  // 默认城市（首次进入、未授权定位时使用）
  defaultCity: {
    name: '郑州',
    adm: '河南',
    qid: '101180101',
    lat: 34.7466,
    lon: 113.6253
  },

  // 数据缓存有效期（毫秒）
  cacheTTL: 10 * 60 * 1000,
  // 接口超时时间（毫秒）
  timeout: 8000
};
