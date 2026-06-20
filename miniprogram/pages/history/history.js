const app = getApp()
const api = require('../../utils/api')
const util = require('../../utils/util')

Page({
  data: {
    activeTab: 'all',
    tabs: [
      { key: 'all', label: '全部' },
      { key: 'completed', label: '已完成' },
      { key: 'processing', label: '转换中' },
      { key: 'failed', label: '失败' }
    ],
    historyList: [],
    filteredList: []
  },

  onLoad() {
    this.loadHistory()
  },

  onShow() {
    this.loadHistory()
  },

  switchTab(e) {
    const tab = e.currentTarget.dataset.tab
    this.setData({ activeTab: tab })
    this.filterList(tab)
  },

  filterList(tab) {
    const all = this.data.historyList
    const filtered = tab === 'all' ? all : all.filter(t => t.status === tab)
    this.setData({ filteredList: filtered })
  },

  loadHistory() {
    const userId = app.globalData.userId
    if (!userId) return

    util.showLoading('加载中...')

    api.getConvertHistory(userId).then(res => {
      util.hideLoading()

      const statusMap = {
        'pending': '等待中',
        'processing': '转换中',
        'completed': '已完成',
        'failed': '失败'
      }

      const history = res.tasks.map(task => ({
        ...task,
        statusText: statusMap[task.status] || task.status,
        paymentLabel: task.payment_type === 'credits' ? '消耗积分' : '使用权益',
        paymentText: task.payment_type === 'credits' ? `${task.credit_cost}` : '免费次数',
        created_at: util.formatTime(new Date(task.created_at))
      }))

      this.setData({ historyList: history })
      this.filterList(this.data.activeTab)
    }).catch(() => {
      util.hideLoading()
      util.showToast('加载失败')
    })
  },

  downloadFile(e) {
    const taskId = e.currentTarget.dataset.id
    const task = this.data.historyList.find(t => t.id === taskId)

    if (!task || !task.result_file_id) {
      util.showToast('文件不存在')
      return
    }

    util.showLoading('下载中...')
    wx.downloadFile({
      url: api.getDownloadUrl(task.result_file_id, `converted.${task.target_format}`),
      success: (res) => {
        util.hideLoading()
        if (res.statusCode === 200) {
          util.showToast('下载完成，正在打开', 'success')
          wx.openDocument({
            filePath: res.tempFilePath,
            fileType: task.target_format === 'jpeg' ? 'jpg' : task.target_format,
            showMenu: true,
            success: () => util.showToast('文件已打开', 'success'),
            fail: (err) => {
              console.error('预览历史文件失败', err, {
                tempFilePath: res.tempFilePath,
                targetFormat: task.target_format
              })
              wx.showModal({
                title: '预览失败',
                content: err.errMsg || '文件已经下载成功，但微信无法打开预览。',
                showCancel: false
              })
            }
          })
        } else {
          wx.showModal({
            title: '下载失败',
            content: `HTTP ${res.statusCode}`,
            showCancel: false
          })
        }
      },
      fail: (err) => {
        util.hideLoading()
        console.error('下载历史文件失败', err)
        wx.showModal({
          title: '下载失败',
          content: err.errMsg || '请检查网络后重试',
          showCancel: false
        })
      }
    })
  },

  convertAgain(e) {
    const { source, target } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/convert/convert?source=${source}&target=${target}`
    })
  },

  goHome() {
    wx.switchTab({ url: '/pages/index/index' })
  }
})
