/**
 * 通用格式化工具
 */

/** 秒 -> mm:ss / hh:mm:ss */
function formatDuration(seconds) {
  const total = Math.max(0, Math.floor(Number(seconds) || 0))
  const h = Math.floor(total / 3600)
  const m = Math.floor((total % 3600) / 60)
  const s = total % 60
  const pad = (n) => (n < 10 ? '0' + n : '' + n)
  return h > 0 ? `${pad(h)}:${pad(m)}:${pad(s)}` : `${pad(m)}:${pad(s)}`
}

/** 秒 -> 中文时长，如 1小时58分 */
function formatDurationCN(seconds) {
  const total = Math.max(0, Math.floor(Number(seconds) || 0))
  const h = Math.floor(total / 3600)
  const m = Math.floor((total % 3600) / 60)
  if (h > 0) return `${h}小时${m}分`
  return `${m}分钟`
}

/** 数字 -> 1.2万 / 3.4亿 */
function formatCount(num) {
  const n = Number(num) || 0
  if (n >= 100000000) return (n / 100000000).toFixed(1) + '亿'
  if (n >= 10000) return (n / 10000).toFixed(1) + '万'
  return String(n)
}

/** 时间戳 -> 2024-06-18 */
function formatDate(timestamp) {
  const d = new Date(Number(timestamp) || Date.now())
  const pad = (n) => (n < 10 ? '0' + n : '' + n)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

/** 时间戳 -> 刚刚 / 12分钟前 / 3天前 / 2024-06-18 */
function formatRelative(timestamp) {
  const diff = Date.now() - (Number(timestamp) || 0)
  const minute = 60 * 1000
  const hour = 60 * minute
  const day = 24 * hour
  if (diff < minute) return '刚刚'
  if (diff < hour) return Math.floor(diff / minute) + '分钟前'
  if (diff < day) return Math.floor(diff / hour) + '小时前'
  if (diff < day * 7) return Math.floor(diff / day) + '天前'
  return formatDate(timestamp)
}

/** 数值区间裁剪 */
function clamp(value, min, max) {
  return Math.min(Math.max(value, min), max)
}

module.exports = {
  formatDuration,
  formatDurationCN,
  formatCount,
  formatDate,
  formatRelative,
  clamp
}
