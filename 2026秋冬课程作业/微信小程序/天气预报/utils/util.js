/**
 * 通用工具函数
 */

/** 补零：9 -> "09" */
function pad(n) {
  return n < 10 ? '0' + n : '' + n;
}

/** 时间戳/字符串 -> { date: '2026-12-10', time: '08:05' } */
function parseTime(input) {
  const d = input instanceof Date ? input : new Date(input);
  if (isNaN(d.getTime())) return { date: '', time: '', hour: '' };
  return {
    date: d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()),
    time: pad(d.getHours()) + ':' + pad(d.getMinutes()),
    hour: pad(d.getHours())
  };
}

/** '2026-12-10' -> '12/10' */
function shortDate(str) {
  const parts = String(str).split('-');
  if (parts.length < 3) return str;
  return parts[1] + '/' + parts[2];
}

/** 星期：0 -> 周日 */
function weekday(input) {
  const weeks = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
  const d = new Date(String(input).replace(/-/g, '/'));
  if (isNaN(d.getTime())) return '';
  return weeks[d.getDay()];
}

/** 今天 / 明天 / 后天，其余返回星期 */
function dayLabel(dateStr) {
  const today = parseTime(new Date()).date;
  const d = new Date(String(dateStr).replace(/-/g, '/'));
  const now = new Date();
  const base = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const diff = Math.round((d - base) / 86400000);
  if (diff === 0) return '今天';
  if (diff === 1) return '明天';
  if (diff === 2) return '后天';
  return weekday(dateStr);
}

/** 相对时间描述：刚刚 / 5 分钟前 */
function timeAgo(ts) {
  const diff = Date.now() - ts;
  if (diff < 60 * 1000) return '刚刚更新';
  if (diff < 60 * 60 * 1000) return Math.floor(diff / 60000) + ' 分钟前更新';
  return parseTime(ts).time + ' 更新';
}

/** 读取缓存（带过期判断） */
function getCache(key, ttl) {
  try {
    const raw = wx.getStorageSync(key);
    if (!raw || !raw.ts) return null;
    if (ttl && Date.now() - raw.ts > ttl) return null;
    return raw.data;
  } catch (e) {
    return null;
  }
}

/** 写入缓存 */
function setCache(key, data) {
  try {
    wx.setStorageSync(key, { ts: Date.now(), data: data });
  } catch (e) {
    // 存储失败不影响主流程
  }
}

/** 轻提示 */
function toast(title) {
  wx.showToast({ title: title, icon: 'none', duration: 1600 });
}

module.exports = {
  pad: pad,
  parseTime: parseTime,
  shortDate: shortDate,
  weekday: weekday,
  dayLabel: dayLabel,
  timeAgo: timeAgo,
  getCache: getCache,
  setCache: setCache,
  toast: toast
};
