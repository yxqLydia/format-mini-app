const app = getApp()
const api = require('../../utils/api')
const util = require('../../utils/util')

Page({
  data: {
    creditBalance: 0,
    freeConversions: 0,
    checkin: {
      checked: false,
      consecutive: 0
    },
    rechargeOptions: [
      { amount: 1,  credits: 10,  badge: '' },
      { amount: 5,  credits: 50,  badge: '' },
      { amount: 10, credits: 100, badge: '推荐', badgeColor: '#7C6AF7', badgeBg: '#EEF0FF' },
      { amount: 50, credits: 500, badge: '超值', badgeColor: '#F76A6A', badgeBg: '#FFEEEE' }
    ],
    creditHistory: []
  },

  onLoad() {
    this.loadData()
  },

  onShow() {
    this.loadData()
  },

  loadData() {
    const userId = app.globalData.userId
    if (!userId) return

    this.loadCreditBalance(userId)
    this.loadCreditHistory(userId)
    this.loadCheckinStatus(userId)
  },

  loadCheckinStatus(userId) {
    api.getCheckinStatus(userId).then(res => {
      this.setData({
        checkin: {
          checked: res.checked_in_today,
          consecutive: res.consecutive_days || 0
        }
      })
    }).catch(() => {})
  },

  onCheckin() {
    if (this.data.checkin.checked) {
      util.showToast('今日已签到')
      return
    }
    api.checkin(app.globalData.userId).then(res => {
      if (res.success) {
        util.showToast(`签到成功 +${res.consecutive_days >= 7 && res.consecutive_days % 7 === 0 ? 4 : 1} 积分`, 'success')
        this.setData({
          checkin: { checked: true, consecutive: res.consecutive_days }
        })
        this.loadData()
      } else {
        util.showToast(res.message || '签到失败')
      }
    }).catch(() => util.showToast('签到失败'))
  },

  loadCreditBalance(userId) {
    api.getCreditBalance(userId).then(res => {
      this.setData({
        creditBalance: res.balance,
        freeConversions: res.free_conversions_left
      })
    })
  },

  loadCreditHistory(userId) {
    api.getCreditHistory(userId, 20).then(res => {
      const history = res.logs.map(log => ({
        ...log,
        created_at: util.formatTime(new Date(log.created_at))
      }))
      this.setData({
        creditHistory: history
      })
    })
  },

  scrollToRecharge() {
    // 页面本身可滚动，点击后用户自行下滑到充值区域
    wx.pageScrollTo({ scrollTop: 600, duration: 300 })
  },

  watchAd() {    wx.showModal({
      title: '观看广告',
      content: '观看完整广告视频可获得 2 积分奖励',
      confirmText: '观看',
      success: (res) => {
        if (res.confirm) {
          this.simulateAdReward()
        }
      }
    })
  },

  simulateAdReward() {
    util.showLoading('加载广告中...')
    
    setTimeout(() => {
      util.hideLoading()
      
      const userId = app.globalData.userId
      api.getAdReward(userId).then(res => {
        util.showToast('获得 2 积分奖励', 'success')
        this.loadData()
      }).catch(err => {
        util.showToast('获取奖励失败')
      })
    }, 1500)
  },

  recharge(e) {
    const amount = e.currentTarget.dataset.amount
    const credits = amount * 10

    wx.showModal({
      title: '充值积分',
      content: `支付 ¥${amount} 获得 ${credits} 积分`,
      confirmText: '支付',
      success: (res) => {
        if (res.confirm) {
          this.processRecharge(amount)
        }
      }
    })
  },

  processRecharge(amount) {
    util.showLoading('处理支付中...')
    
    setTimeout(() => {
      util.hideLoading()
      
      const userId = app.globalData.userId
      api.rechargeCredits(userId, amount).then(res => {
        util.showToast('充值成功', 'success')
        this.loadData()
      }).catch(err => {
        util.showToast('充值失败')
      })
    }, 1500)
  }
})
