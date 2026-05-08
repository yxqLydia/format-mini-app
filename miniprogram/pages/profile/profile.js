const app = getApp()
const api = require('../../utils/api')
const util = require('../../utils/util')

Page({
  data: {
    userInfo: {},
    memberLevelText: '普通会员'
  },

  onLoad() {
    this.loadUserInfo()
  },

  onShow() {
    this.loadUserInfo()
  },

  loadUserInfo() {
    const userId = app.globalData.userId
    if (!userId) return

    api.getUserProfile(userId).then(res => {
      const levelMap = {
        'free': '普通会员',
        'silver': '白银会员',
        'gold': '黄金会员'
      }
      
      this.setData({
        userInfo: res,
        memberLevelText: levelMap[res.membership_level] || '普通会员'
      })
    }).catch(err => {
      console.error('获取用户信息失败', err)
    })
  },

  goCredits() {
    wx.switchTab({
      url: '/pages/credits/credits'
    })
  },

  goHistory() {
    wx.switchTab({
      url: '/pages/history/history'
    })
  },

  showAbout() {
    wx.showModal({
      title: '关于我们',
      content: '格式转换小程序\n\n提供一站式文件格式转换服务，支持 Markdown、PDF、Word、图片等多种格式互转。\n\n版本：1.0.0',
      showCancel: false
    })
  },

  showFeedback() {
    wx.showModal({
      title: '意见反馈',
      content: '如有问题或建议，请联系我们：\n\n邮箱：support@example.com',
      showCancel: false
    })
  }
})
