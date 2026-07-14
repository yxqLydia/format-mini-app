const app = getApp()
const api = require('../../utils/api')

Page({
  data: {
    isLoggedIn: false,
    userInfo: {},
    inviteCode: '',
    memberLevelText: '普通会员',
    showLoginModal: false,
    loginLoading: false,
    inviteCodeInput: '',
    // 编辑资料弹窗
    showEditModal: false,
    editAvatarUrl: '',
    editNickname: '',
    editLoading: false
  },

  onLoad() {
    this.refreshLoginState()
  },

  onShow() {
    const loggedIn = app.isLoggedIn()
    if (loggedIn) {
      this.setData({ isLoggedIn: true })
      this.loadUserInfo()
    } else {
      this.setData({ isLoggedIn: false, userInfo: {}, memberLevelText: '普通会员' })
    }
  },

  refreshLoginState() {
    const loggedIn = app.isLoggedIn()
    this.setData({ isLoggedIn: loggedIn })

    if (loggedIn) {
      this.loadUserInfo()
    } else {
      this.setData({
        userInfo: {},
        memberLevelText: '普通会员'
      })
    }
  },

  loadUserInfo() {
    const userId = app.globalData.userId
    if (!userId) return

    api.getUserProfile(userId).then(res => {
      const remoteUrl = app.resolveUrl(res.avatar_url)
      app.downloadAvatarToLocal(remoteUrl).then(localPath => {
        res.avatar_url = localPath || remoteUrl
        const levelMap = {
          'free': '普通会员',
          'silver': '白银会员',
          'gold': '黄金会员'
        }
        this.setData({
          userInfo: res,
          inviteCode: res.invite_code || '',
          memberLevelText: levelMap[res.membership_level] || '普通会员'
        })
      })
    }).catch(err => {
      console.error('获取用户信息失败', err)
    })
  },

  // ── 登录 ──

  handleLogin() {
    if (app.isLoggedIn()) return
    // 分享链接带进来的邀请码自动填入输入框，用户可改可清空
    this.setData({
      showLoginModal: true,
      loginLoading: false,
      inviteCodeInput: app.globalData.pendingInviteCode || ''
    })
  },

  wechatQuickLogin() {
    console.log('[登录] 微信一键登录按钮被点击')
    this.setData({ loginLoading: true })
    app.silentLogin(this.data.inviteCodeInput).then(userInfo => {
      const remoteUrl = userInfo.avatar_url
      app.downloadAvatarToLocal(remoteUrl).then(localPath => {
        userInfo.avatar_url = localPath || remoteUrl
        console.log('[登录] 成功, avatar_url:', userInfo.avatar_url)
        const levelMap = { 'free': '普通会员', 'silver': '白银会员', 'gold': '黄金会员' }
        this.setData({
          loginLoading: false,
          showLoginModal: false,
          isLoggedIn: true,
          userInfo: userInfo,
          inviteCode: userInfo.invite_code || '',
          memberLevelText: levelMap[userInfo.membership_level] || '普通会员'
        })
        wx.showToast({ title: '登录成功', icon: 'success' })
      })
    }).catch(err => {
      console.error('[登录] 失败:', err)
      this.setData({ loginLoading: false })
      wx.showModal({
        title: '登录失败',
        content: '无法连接服务器，请检查网络或稍后重试。',
        showCancel: false
      })
    })
  },

  closeLoginModal() {
    this.setData({ showLoginModal: false })
  },

  onInviteCodeInput(e) {
    this.setData({ inviteCodeInput: e.detail.value })
  },

  // ── 编辑资料 ──

  preventBubble() {
    // 仅用于 catchtap 阻止事件冒泡，不做任何操作
  },

  openEditModal() {
    if (!app.isLoggedIn()) return
    // 当前头像可能是本地临时路径（真机已下载过），直接用即可
    this.setData({
      showEditModal: true,
      editAvatarUrl: this.data.userInfo.avatar_url || '',
      editNickname: this.data.userInfo.nickname || '',
      editLoading: false
    })
  },

  onEditChooseAvatar(e) {
    const avatarUrl = e.detail.avatarUrl
    console.log('[编辑] 选择头像:', avatarUrl)
    if (avatarUrl) {
      this.setData({ editAvatarUrl: avatarUrl })
    }
  },

  onEditNicknameInput(e) {
    this.setData({ editNickname: e.detail.value })
  },

  onEditNicknameBlur(e) {
    this.setData({ editNickname: e.detail.value })
  },

  closeEditModal() {
    this.setData({ showEditModal: false })
  },

  saveProfile() {
    const { editNickname } = this.data
    if (!editNickname.trim()) {
      wx.showToast({ title: '昵称不能为空', icon: 'none' })
      return
    }

    this.setData({ editLoading: true })
    const userId = app.globalData.userId

    const doSave = (newAvatarUrl) => {
      api.updateProfile(userId, editNickname.trim()).then(res => {
        const remoteUrl = app.resolveUrl(res.avatar_url)
        app.downloadAvatarToLocal(remoteUrl).then(localPath => {
          const finalAvatar = localPath || remoteUrl
          console.log('[保存] 最终 avatar_url:', finalAvatar)
          res.avatar_url = finalAvatar
          app.globalData.userInfo = res

          const levelMap = { 'free': '普通会员', 'silver': '白银会员', 'gold': '黄金会员' }
          this.setData({
            editLoading: false,
            showEditModal: false,
            userInfo: res,
            memberLevelText: levelMap[res.membership_level] || '普通会员'
          })
          wx.showToast({ title: '保存成功', icon: 'success' })
        })
      }).catch(err => {
        console.error('[保存] updateProfile 失败:', err)
        this.setData({ editLoading: false, showEditModal: false })
        wx.showModal({
          title: '保存失败',
          content: '资料更新失败，请重试。',
          showCancel: false
        })
      })
    }

    if (this.data.editAvatarUrl && this.data.editAvatarUrl !== this.data.userInfo.avatar_url) {
      console.log('[保存] 上传头像, editAvatarUrl:', this.data.editAvatarUrl)
      api.uploadAvatar(userId, this.data.editAvatarUrl).then(res => {
        console.log('[保存] 头像上传成功, 返回:', res)
        doSave(res.avatar_url)
      }).catch(err => {
        console.error('[保存] 头像上传失败:', err)
        this.setData({ editLoading: false, showEditModal: false })
        wx.showModal({
          title: '保存失败',
          content: '头像上传失败，请重试。',
          showCancel: false
        })
      })
    } else {
      console.log('[保存] 头像未变更, 直接更新昵称')
      doSave(null)
    }
  },

  // ── 退出 / 切换 ──

  handleLogout() {
    wx.showModal({
      title: '退出登录',
      content: '确定要退出当前账户吗？',
      confirmColor: '#E53935',
      success: (res) => {
        if (res.confirm) {
          wx.clearStorageSync()
          app.globalData.userId = null
          app.globalData.userInfo = null
          this.setData({
            isLoggedIn: false,
            userInfo: {},
            memberLevelText: '普通会员'
          })
          wx.showToast({ title: '已退出登录', icon: 'success' })
        }
      }
    })
  },

  handleSwitchAccount() {
    wx.showModal({
      title: '切换账户',
      content: '切换账户需要先退出当前账户，是否继续？',
      success: (res) => {
        if (res.confirm) {
          wx.clearStorageSync()
          app.globalData.userId = null
          app.globalData.userInfo = null
          this.setData({
            isLoggedIn: false,
            userInfo: {},
            memberLevelText: '普通会员'
          })
          this.handleLogin()
        }
      }
    })
  },

  goCredits() {
    wx.switchTab({ url: '/pages/credits/credits' })
  },

  copyInviteCode() {
    const code = this.data.inviteCode
    if (!code) return
    wx.setClipboardData({
      data: code,
      success: () => wx.showToast({ title: '邀请码已复制', icon: 'success' })
    })
  },

  onShareAppMessage() {
    const code = this.data.inviteCode
    return {
      title: '圆圆转换器 · 文档格式一键转换',
      path: code ? `/pages/index/index?invite_code=${code}` : '/pages/index/index'
    }
  },

  onShareTimeline() {
    const code = this.data.inviteCode
    const query = code ? `invite_code=${code}` : ''
    return {
      title: '圆圆转换器 · 文档格式一键转换',
      query
    }
  },

  watchAd() {
    const userId = app.globalData.userId
    if (!userId) return

    wx.showModal({
      title: '领取积分',
      content: '观看完整广告视频可获得 2 积分奖励',
      confirmText: '观看',
      success: (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '加载广告中...' })
          setTimeout(() => {
            wx.hideLoading()
            api.getAdReward(userId).then(res => {
              wx.showToast({ title: '获得 2 积分奖励', icon: 'success' })
              this.loadUserInfo()
            }).catch(err => {
              wx.showToast({ title: '获取奖励失败', icon: 'none' })
            })
          }, 1500)
        }
      }
    })
  },

  goHistory() {
    wx.switchTab({ url: '/pages/history/history' })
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