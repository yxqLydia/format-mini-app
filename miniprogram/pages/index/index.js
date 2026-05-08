const app = getApp()
const api = require('../../utils/api')

Page({
  data: {
    userInfo: {},
    markdownConverts: [
      { target: 'docx', name: 'MD → Word', icon: '📘', credit: 2 },
      { target: 'pdf', name: 'MD → PDF', icon: '📄', credit: 2 },
      { target: 'txt', name: 'MD → TXT', icon: '📝', credit: 1 },
      { target: 'html', name: 'MD → HTML', icon: '🌐', credit: 1 }
    ],
    pdfConverts: [
      { target: 'docx', name: 'PDF → Word', icon: '📘', credit: 5 },
      { target: 'jpg', name: 'PDF → 图片', icon: '🖼️', credit: 5 }
    ],
    wordConverts: [
      { target: 'pdf', name: 'Word → PDF', icon: '📄', credit: 2 },
      { target: 'txt', name: 'Word → TXT', icon: '📝', credit: 2 }
    ],
    imageConverts: [
      { source: 'jpg', target: 'pdf', name: '图片 → PDF', icon: '📄', credit: 2 },
      { source: 'png', target: 'pdf', name: '图片 → PDF', icon: '📄', credit: 2 }
    ]
  },

  onLoad() {
    this.loadUserInfo()
  },

  onShow() {
    this.loadUserInfo()
  },

  loadUserInfo() {
    const userId = app.globalData.userId
    if (userId) {
      api.getUserProfile(userId).then(res => {
        this.setData({
          userInfo: res
        })
      }).catch(err => {
        console.error('获取用户信息失败', err)
      })
    }
  },

  goConvert(e) {
    const { source, target } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/convert/convert?source=${source}&target=${target}`
    })
  }
})
