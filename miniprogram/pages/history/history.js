const app = getApp()
const api = require('../../utils/api')
const util = require('../../utils/util')

Page({
  data: {
    historyList: []
  },

  onLoad() {
    this.loadHistory()
  },

  onShow() {
    this.loadHistory()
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
        created_at: util.formatTime(new Date(task.created_at))
      }))
      
      this.setData({
        historyList: history
      })
    }).catch(err => {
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

    wx.downloadFile({
      url: api.getDownloadUrl(task.result_file_id),
      success: (res) => {
        if (res.statusCode === 200) {
          wx.openDocument({
            filePath: res.tempFilePath,
            success: () => {
              util.showToast('文件已打开', 'success')
            }
          })
        }
      },
      fail: () => {
        util.showToast('下载失败')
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
    wx.switchTab({
      url: '/pages/index/index'
    })
  }
})
