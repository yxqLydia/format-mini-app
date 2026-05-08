App({
  globalData: {
    userInfo: null,
    userId: null,
    apiBase: 'http://localhost:8000/api'
  },

  onLaunch() {
    this.checkLogin()
  },

  checkLogin() {
    const userId = wx.getStorageSync('userId')
    if (userId) {
      this.globalData.userId = userId
      this.getUserInfo(userId)
    } else {
      this.login()
    }
  },

  login() {
    wx.login({
      success: (res) => {
        if (res.code) {
          wx.request({
            url: `${this.globalData.apiBase}/auth/login`,
            method: 'POST',
            data: {
              code: res.code
            },
            success: (response) => {
              if (response.data) {
                this.globalData.userId = response.data.id
                this.globalData.userInfo = response.data
                wx.setStorageSync('userId', response.data.id)
              }
            }
          })
        }
      }
    })
  },

  getUserInfo(userId) {
    wx.request({
      url: `${this.globalData.apiBase}/auth/profile`,
      data: { user_id: userId },
      success: (res) => {
        if (res.data) {
          this.globalData.userInfo = res.data
        }
      }
    })
  }
})
