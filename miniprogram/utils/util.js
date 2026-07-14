function formatTime(date) {
  const year = date.getFullYear()
  const month = date.getMonth() + 1
  const day = date.getDate()
  const hour = date.getHours()
  const minute = date.getMinutes()
  const second = date.getSeconds()

  return `${[year, month, day].map(formatNumber).join('-')} ${[hour, minute, second].map(formatNumber).join(':')}`
}

function formatNumber(n) {
  n = n.toString()
  return n[1] ? n : `0${n}`
}

function formatFileSize(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return (bytes / Math.pow(k, i)).toFixed(2) + ' ' + sizes[i]
}

function getFormatName(format) {
  const formatMap = {
    'md': 'Markdown',
    'doc': 'Word 97-2003',
    'docx': 'Word',
    'pdf': 'PDF',
    'txt': 'TXT',
    'html': 'HTML',
    'jpg': 'JPG图片',
    'jpeg': 'JPEG图片',
    'png': 'PNG图片'
  }
  return formatMap[format] || format.toUpperCase()
}

function showToast(title, icon = 'none') {
  wx.showToast({
    title,
    icon,
    duration: 2000
  })
}

function showLoading(title = '加载中...') {
  wx.showLoading({
    title,
    mask: true
  })
}

function hideLoading() {
  wx.hideLoading()
}

module.exports = {
  formatTime,
  formatFileSize,
  getFormatName,
  showToast,
  showLoading,
  hideLoading
}
