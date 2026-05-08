const API_BASE = 'http://localhost:8000/api'

function request(url, options = {}) {
  return new Promise((resolve, reject) => {
    wx.request({
      url: `${API_BASE}${url}`,
      method: options.method || 'GET',
      data: options.data || {},
      header: options.header || {},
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

  // 文件转换
  getConvertTypes() {
    return request('/convert/types')
  },

  uploadFile(userId, filePath) {
    return new Promise((resolve, reject) => {
      wx.uploadFile({
        url: `${API_BASE}/convert/upload`,
        filePath: filePath,
        name: 'file',
        formData: { user_id: userId },
        success: (res) => {
          const data = JSON.parse(res.data)
          resolve(data)
        },
        fail: reject
      })
    })
  },

  executeConvert(userId, sourceFormat, targetFormat, fileId) {
    return request('/convert/execute', {
      method: 'POST',
      data: {
        source_format: sourceFormat,
        target_format: targetFormat,
        file_id: fileId
      },
      header: {
        'Content-Type': 'application/json'
      }
    }).then(res => {
      return request(`/convert/execute?user_id=${userId}`, {
        method: 'POST',
        data: {
          source_format: sourceFormat,
          target_format: targetFormat,
          file_id: fileId
        }
      })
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

  getDownloadUrl(fileId) {
    return `${API_BASE}/files/download/${fileId}`
  }
}

module.exports = api
