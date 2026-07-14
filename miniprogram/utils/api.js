// 统一从 app.globalData 读取，避免多处硬编码 IP 不一致
function getApiBase() {
  const app = getApp()
  return (app && app.globalData && app.globalData.apiBase) || 'http://172.16.50.159:8000/api'
}

function request(url, options = {}) {
  const method = options.method || 'GET'
  const isBodyMethod = method === 'POST' || method === 'PUT' || method === 'DELETE'
  const header = Object.assign({}, options.header || {})
  if (isBodyMethod && !header['Content-Type'] && !header['content-type']) {
    header['Content-Type'] = 'application/json'
  }
  return new Promise((resolve, reject) => {
    wx.request({
      url: `${getApiBase()}${url}`,
      method,
      data: options.data || {},
      header,
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data)
        } else {
          reject(res)
        }
      },
      fail: reject
    })
  })
}

const api = {
  // 用户认证
  login(code, nickname, avatarUrl) {
    return request('/auth/login', {
      method: 'POST',
      data: { code, nickname, avatar_url: avatarUrl }
    })
  },

  getUserProfile(userId) {
    return request('/auth/profile', {
      data: { user_id: userId }
    })
  },

  updateProfile(userId, nickname, avatarUrl) {
    return request(`/auth/profile?user_id=${userId}`, {
      method: 'PUT',
      data: { nickname, avatar_url: avatarUrl }
    })
  },

  uploadAvatar(userId, filePath) {
    return new Promise((resolve, reject) => {
      wx.uploadFile({
        url: `${getApiBase()}/auth/upload-avatar?user_id=${userId}`,
        filePath: filePath,
        name: 'file',
        success: (res) => {
          let data = {}
          try {
            data = JSON.parse(res.data)
          } catch (e) {
            reject({ errMsg: '响应解析失败', raw: res.data })
            return
          }

          if (res.statusCode === 200) {
            resolve(data)
          } else {
            reject({ statusCode: res.statusCode, data })
          }
        },
        fail: reject
      })
    })
  },

  // 积分系统
  getCreditBalance(userId) {
    return request('/credits/balance', {
      data: { user_id: userId }
    })
  },

  rechargeCredits(userId, amount) {
    return request('/credits/recharge', {
      method: 'POST',
      data: { user_id: userId, amount }
    })
  },

  getAdReward(userId) {
    return request('/credits/ad-reward', {
      method: 'POST',
      data: { user_id: userId }
    })
  },

  getCreditHistory(userId, limit = 50, offset = 0) {
    return request('/credits/history', {
      data: { user_id: userId, limit, offset }
    })
  },

  getCheckinStatus(userId) {
    return request('/credits/checkin-status', {
      data: { user_id: userId }
    })
  },

  checkin(userId) {
    return request(`/credits/checkin?user_id=${userId}`, {
      method: 'POST'
    })
  },

  // 文件转换
  getConvertTypes() {
    return request('/convert/types')
  },

  uploadFile(userId, filePath) {
    return new Promise((resolve, reject) => {
      wx.uploadFile({
        url: `${getApiBase()}/convert/upload`,
        filePath: filePath,
        name: 'file',
        formData: { user_id: userId },
        success: (res) => {
          let data = {}
          try {
            data = JSON.parse(res.data)
          } catch (e) {
            reject({ errMsg: '响应解析失败', raw: res.data })
            return
          }

          if (res.statusCode === 200) {
            resolve(data)
          } else {
            reject({ statusCode: res.statusCode, data })
          }
        },
        fail: reject
      })
    })
  },

  convertFromText(userId, content, targetFormat, sourceFormat = 'md') {
    return request('/convert/text', {
      method: 'POST',
      data: { user_id: userId, content, target_format: targetFormat, source_format: sourceFormat },
      header: { 'Content-Type': 'application/json' }
    })
  },

  executeConvert(userId, sourceFormat, targetFormat, fileId) {
    return request(`/convert/execute?user_id=${userId}`, {
      method: 'POST',
      data: {
        source_format: sourceFormat,
        target_format: targetFormat,
        file_id: fileId
      },
      header: { 'Content-Type': 'application/json' }
    })
  },

  getConvertResult(taskId) {
    return request(`/convert/result/${taskId}`)
  },

  getConvertHistory(userId, limit = 50, offset = 0) {
    return request('/convert/history', {
      data: { user_id: userId, limit, offset }
    })
  },

  getDownloadUrl(fileId, fileName) {
    const suffix = fileName ? `/${encodeURIComponent(fileName)}` : ''
    return `${getApiBase()}/files/download/${fileId}${suffix}`
  }
}

module.exports = api
