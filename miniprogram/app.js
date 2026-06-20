App({
  globalData: {
    userInfo: null,
    userId: null,
    apiBase: 'http://192.168.0.102:8000/api',
    serverUrl: 'http://192.168.0.102:8000'
  },

  // 将相对路径 URL 转为完整 URL（兼容新旧数据）
  resolveUrl(relativeUrl) {
    if (!relativeUrl) return ''
    if (relativeUrl.startsWith('http') || relativeUrl.startsWith('wxfile')) return relativeUrl
    return this.globalData.serverUrl + relativeUrl
  },

  onLaunch(options) {
    this.parseInviteCode(options)
    this.checkLogin()
  },

  // 从分享链接里解析邀请码（query.invite_code 或 scene 解码后的 invite_code）
  parseInviteCode(options) {
    if (!options) return
    let code = options.query && options.query.invite_code
    if (!code && options.scene) {
      // scene 可能是 'invite_code=XXXXXX' 这种形式
      try {
        const scene = decodeURIComponent(options.scene)
        const m = scene.match(/invite_code[=:](\w+)/)
        if (m) code = m[1]
      } catch (e) {}
    }
    if (code) {
      this.globalData.pendingInviteCode = code
      console.log('[app] 检测到邀请码:', code)
    }
  },

  // 一次性消费邀请码（登录时使用，避免重复绑定）
  consumeInviteCode() {
    const code = this.globalData.pendingInviteCode
    this.globalData.pendingInviteCode = null
    return code
  },

  checkLogin() {
    const userId = wx.getStorageSync('userId')
    if (userId) {
      this.globalData.userId = userId
      this.getUserInfo(userId)
    }
    // 未登录时不自动弹授权，等用户触发操作时再引导
  },

  // 确保已登录，未登录时返回 false，调用方负责弹授权弹窗
  isLoggedIn() {
    return !!this.globalData.userId
  },

  // 静默登录（仅获取 openid，不需要用户授权）
  silentLogin() {
    return new Promise((resolve, reject) => {
      wx.login({
        success: (res) => {
          console.log('[silentLogin] wx.login 成功, code:', res.code)
          if (res.code) {
            wx.request({
              url: `${this.globalData.apiBase}/auth/login`,
              method: 'POST',
              header: { 'Content-Type': 'application/json' },
              data: { code: res.code, invited_by_code: this.consumeInviteCode() },
              timeout: 10000,
              success: (response) => {
                console.log('[silentLogin] 后端响应:', response.statusCode, response.data)
                if (response.statusCode === 200 && response.data) {
                  const remoteUrl = this.resolveUrl(response.data.avatar_url)
                  this.downloadAvatarToLocal(remoteUrl).then(localPath => {
                    response.data.avatar_url = localPath || remoteUrl
                    this.globalData.userId = response.data.id
                    this.globalData.userInfo = response.data
                    wx.setStorageSync('userId', response.data.id)
                    resolve(response.data)
                  })
                } else {
                  reject(response)
                }
              },
              fail: (err) => {
                console.error('[silentLogin] 网络请求失败:', err)
                reject(err)
              }
            })
          } else {
            reject(new Error('wx.login failed'))
          }
        },
        fail: (err) => {
          console.error('[silentLogin] wx.login 失败:', err)
          reject(err)
        }
      })
    })
  },

  // 登录并更新用户信息（昵称+头像），用于授权弹窗确认后调用
  loginWithProfile(nickname, avatarUrl) {
    return new Promise((resolve, reject) => {
      wx.login({
        success: (res) => {
          if (res.code) {
            wx.request({
              url: `${this.globalData.apiBase}/auth/login`,
              method: 'POST',
              header: { 'Content-Type': 'application/json' },
              data: { code: res.code, nickname, avatar_url: avatarUrl, invited_by_code: this.consumeInviteCode() },
              success: (response) => {
                if (response.statusCode === 200 && response.data) {
                  response.data.avatar_url = this.resolveUrl(response.data.avatar_url)
                  this.globalData.userId = response.data.id
                  this.globalData.userInfo = response.data
                  wx.setStorageSync('userId', response.data.id)
                  resolve(response.data)
                } else {
                  reject(response)
                }
              },
              fail: reject
            })
          } else {
            reject(new Error('wx.login failed'))
          }
        },
        fail: reject
      })
    })
  },

  // 将 HTTP 头像 URL 下载到本地临时路径，解决真机 <image> 不支持 HTTP 的问题
  downloadAvatarToLocal(httpUrl) {
    if (!httpUrl) return Promise.resolve('')
    if (!httpUrl.startsWith('http')) return Promise.resolve(httpUrl)
    return new Promise((resolve) => {
      wx.downloadFile({
        url: httpUrl,
        success: (res) => {
          resolve(res.statusCode === 200 ? res.tempFilePath : httpUrl)
        },
        fail: () => resolve(httpUrl)
      })
    })
  },

  getUserInfo(userId) {
    wx.request({
      url: `${this.globalData.apiBase}/auth/profile`,
      data: { user_id: userId },
      success: (res) => {
        if (res.statusCode === 200 && res.data) {
          const remoteUrl = this.resolveUrl(res.data.avatar_url)
          this.downloadAvatarToLocal(remoteUrl).then(localPath => {
            res.data.avatar_url = localPath || remoteUrl
            this.globalData.userInfo = res.data
          })
        }
      }
    })
  }
})
