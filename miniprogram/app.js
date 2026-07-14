App({
  globalData: {
    userInfo: null,
    userId: null,
    apiBase: 'http://172.16.50.159:8000/api',
    serverUrl: 'http://172.16.50.159:8000'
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

  onShow(options) {
    // 冷启动走 onLaunch；但若小程序已在后台运行（如体验者先扫码进过、再点分享卡片），
    // onLaunch 不会再触发，onShow 会带上分享链接的 query，这里补一次解析。
    // parseInviteCode 只在检测到码时才写入，未带码的前台切换不会清空已有值。
    this.parseInviteCode(options)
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
  // inviteCode：调用方显式传入的邀请码（如登录弹窗输入框）；不传则回退到分享链接带来的 pendingInviteCode。
  // 无论用哪个，都把 pendingInviteCode 取走并清空，避免后续重复绑定。
  silentLogin(inviteCode) {
    const pending = this.consumeInviteCode()
    const code = (inviteCode !== undefined ? inviteCode : pending) || null
    return new Promise((resolve, reject) => {
      wx.login({
        success: (res) => {
          console.log('[silentLogin] wx.login 成功, code:', res.code)
          if (res.code) {
            wx.request({
              url: `${this.globalData.apiBase}/auth/login`,
              method: 'POST',
              header: { 'Content-Type': 'application/json' },
              data: { code: res.code, invited_by_code: code },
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
  loginWithProfile(nickname, avatarUrl, inviteCode) {
    const pending = this.consumeInviteCode()
    const code = (inviteCode !== undefined ? inviteCode : pending) || null
    return new Promise((resolve, reject) => {
      wx.login({
        success: (res) => {
          if (res.code) {
            wx.request({
              url: `${this.globalData.apiBase}/auth/login`,
              method: 'POST',
              header: { 'Content-Type': 'application/json' },
              data: { code: res.code, nickname, avatar_url: avatarUrl, invited_by_code: code },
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
