const app = getApp()
const api = require('../../utils/api')
const util = require('../../utils/util')

Page({
  data: {
    sourceFormat: '',
    targetFormat: '',
    fileInfo: null,
    fileSize: '',
    estimatedCredits: 0,
    creditBalance: 0,
    converting: false,
    taskId: '',
    status: '',
    statusText: '',
    statusIcon: '',
    downloadUrl: '',
    errorMessage: '',
    pollTimer: null
  },

  onLoad(options) {
    this.setData({
      sourceFormat: util.getFormatName(options.source),
      targetFormat: util.getFormatName(options.target)
    })
    this.loadCreditBalance()
  },

  onUnload() {
    if (this.data.pollTimer) {
      clearInterval(this.data.pollTimer)
    }
  },

  loadCreditBalance() {
    const userId = app.globalData.userId
    if (userId) {
      api.getCreditBalance(userId).then(res => {
        this.setData({
          creditBalance: res.balance
        })
      })
    }
  },

  chooseFile() {
    wx.chooseMessageFile({
      count: 1,
      type: 'file',
      success: (res) => {
        const file = res.tempFiles[0]
        if (file.size > 50 * 1024 * 1024) {
          util.showToast('文件大小不能超过 50MB')
          return
        }
        
        this.setData({
          fileInfo: {
            path: file.path,
            file_name: file.name,
            file_size: file.size
          },
          fileSize: util.formatFileSize(file.size)
        })
        
        this.estimateCredits(file.size)
      }
    })
  },

  estimateCredits(fileSize) {
    const baseCost = this.getBaseCost()
    const fileSizeMB = fileSize / (1024 * 1024)
    
    let credits = baseCost
    if (fileSizeMB > 2) {
      const extraMB = fileSizeMB - 2
      const extraCost = Math.ceil(extraMB / 2)
      credits += extraCost
    }
    
    this.setData({
      estimatedCredits: credits
    })
  },

  getBaseCost() {
    const source = this.data.sourceFormat.toLowerCase()
    const target = this.data.targetFormat.toLowerCase()
    
    const lowCostPairs = ['md-txt', 'txt-md', 'md-html', 'html-md']
    const mediumCostPairs = ['md-word', 'md-pdf', 'word-txt', 'word-pdf', 'jpg-pdf', 'png-pdf']
    
    const pair = `${source}-${target}`
    
    if (lowCostPairs.includes(pair)) return 1
    if (mediumCostPairs.includes(pair)) return 2
    return 5
  },

  removeFile() {
    this.setData({
      fileInfo: null,
      fileSize: '',
      estimatedCredits: 0
    })
  },

  startConvert() {
    if (this.data.creditBalance < this.data.estimatedCredits) {
      wx.showModal({
        title: '积分不足',
        content: '您的积分不足，是否前往充值？',
        success: (res) => {
          if (res.confirm) {
            wx.switchTab({
              url: '/pages/credits/credits'
            })
          }
        }
      })
      return
    }

    this.setData({ converting: true })
    util.showLoading('上传文件中...')

    const userId = app.globalData.userId
    
    api.uploadFile(userId, this.data.fileInfo.path).then(uploadRes => {
      util.showLoading('开始转换...')
      
      return api.executeConvert(
        userId,
        this.data.sourceFormat.toLowerCase(),
        this.data.targetFormat.toLowerCase(),
        uploadRes.file_id
      )
    }).then(convertRes => {
      util.hideLoading()
      this.setData({
        taskId: convertRes.task_id,
        status: 'processing',
        statusText: '转换中...',
        statusIcon: '⏳'
      })
      
      this.startPolling()
    }).catch(err => {
      util.hideLoading()
      util.showToast('转换失败：' + (err.errMsg || '未知错误'))
      this.setData({ converting: false })
    })
  },

  startPolling() {
    const pollTimer = setInterval(() => {
      this.checkConvertStatus()
    }, 2000)
    
    this.setData({ pollTimer })
  },

  checkConvertStatus() {
    api.getConvertResult(this.data.taskId).then(res => {
      if (res.status === 'completed') {
        clearInterval(this.data.pollTimer)
        this.setData({
          status: 'completed',
          statusText: '转换完成',
          statusIcon: '✓',
          downloadUrl: res.download_url,
          converting: false
        })
        this.loadCreditBalance()
      } else if (res.status === 'failed') {
        clearInterval(this.data.pollTimer)
        this.setData({
          status: 'failed',
          statusText: '转换失败',
          statusIcon: '✕',
          errorMessage: res.error_message || '未知错误',
          converting: false
        })
      }
    })
  },

  downloadFile() {
    wx.downloadFile({
      url: api.getDownloadUrl(this.data.downloadUrl.split('/').pop()),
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

  convertAgain() {
    this.setData({
      fileInfo: null,
      fileSize: '',
      estimatedCredits: 0,
      converting: false,
      taskId: '',
      status: '',
      downloadUrl: '',
      errorMessage: ''
    })
  }
})
