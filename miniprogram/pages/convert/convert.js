const app = getApp()
const api = require('../../utils/api')
const util = require('../../utils/util')

Page({
  data: {
    sourceKey: '',
    targetKey: '',
    sourceFormat: '',
    targetFormat: '',
    isMdSource: false,
    isTextSource: false,  // md / svg 等可粘贴文本的源格式
    inputMode: 'text',   // 'file' | 'text'
    mdText: '',
    hasMdText: false,
    fileInfo: null,
    fileSize: '',
    estimatedCredits: 0,
    creditBalance: 0,
    freeConversionsLeft: 0,
    converting: false,
    taskId: '',
    status: '',
    statusText: '',
    statusIcon: '',
    progress: 0,
    resultFileId: '',
    downloadUrl: '',
    previewTempFilePath: '',
    previewFileType: '',
    predownloadStatus: '',
    errorMessage: '',
    pollTimer: null,
    progressTimer: null,
    // 授权弹窗
    showAuthModal: false,
    loginLoading: false,
    tempAvatarUrl: '',
    tempNickname: '哄哄',
    // 积分不足弹窗
    showCreditModal: false,
    pendingFile: null,
    adWatching: false
  },

  onLoad(options) {
    const isMdSource = options.source === 'md'
    const isTextSource = ['md', 'svg'].includes(options.source)
    this.setData({
      sourceKey: options.source,
      targetKey: options.target,
      sourceFormat: util.getFormatName(options.source),
      targetFormat: util.getFormatName(options.target),
      isMdSource,
      isTextSource,
      inputMode: isTextSource ? 'text' : 'file'
    })
    this.loadUserStatus()
  },

  onUnload() {
    if (this.data.pollTimer) {
      clearInterval(this.data.pollTimer)
    }
    if (this.data.progressTimer) {
      clearInterval(this.data.progressTimer)
    }
  },

  loadUserStatus() {
    const userId = app.globalData.userId
    if (!userId) return
    api.getCreditBalance(userId).then(res => {
      this.setData({
        creditBalance: res.balance,
        freeConversionsLeft: res.free_conversions_left || 0
      })
    })
  },

  // 点击选择文件入口
  switchInputMode(e) {
    this.setData({
      inputMode: e.currentTarget.dataset.mode,
      fileInfo: null,
      mdText: '',
      hasMdText: false,
      estimatedCredits: 0
    })
  },

  onMdTextInput(e) {
    const text = e.detail.value
    const byteLen = this._getUtf8ByteLength(text)
    this.setData({
      mdText: text,
      hasMdText: !!text.trim(),
      estimatedCredits: this._calcCredits(byteLen)
    })
  },

  chooseFile() {
    if (!app.isLoggedIn()) {
      this.setData({
        showAuthModal: true,
        tempAvatarUrl: this.data.tempAvatarUrl || '',
        tempNickname: this.data.tempNickname || '哄哄'
      })
      return
    }
    this._doChooseFile()
  },

  noop() {},

  // 授权弹窗：微信一键登录（老用户）
  onAuthQuickLogin() {
    this.setData({ loginLoading: true })
    app.silentLogin().then(userInfo => {
      util.hideLoading()
      this.setData({
        loginLoading: false,
        showAuthModal: false,
        creditBalance: userInfo.credit_balance || 0,
        freeConversionsLeft: userInfo.free_conversions_left || 0
      })
      this._doChooseFile()
    }).catch(err => {
      this.setData({ loginLoading: false })
      console.error('登录失败', err)
      util.showToast('登录失败，请重试')
    })
  },

  // 授权弹窗：微信新版 chooseAvatar 只返回头像，不返回完整用户信息
  onChooseAvatar(e) {
    const avatarUrl = e.detail.avatarUrl
    this.setData({ tempAvatarUrl: avatarUrl })
  },

  onNicknameInput(e) {
    this.setData({ tempNickname: e.detail.value })
  },

  onAuthConfirm() {
    const nickname = (this.data.tempNickname || '').trim() || '哄哄'
    const avatarUrl = this.data.tempAvatarUrl || '/images/default-avatar.png'

    util.showLoading('登录中...')
    app.loginWithProfile(nickname, avatarUrl).then(userInfo => {
      util.hideLoading()
      this.setData({
        showAuthModal: false,
        tempAvatarUrl: '',
        tempNickname: '哄哄',
        creditBalance: userInfo.credit_balance || 0,
        freeConversionsLeft: userInfo.free_conversions_left || 0
      })
      this._doChooseFile()
    }, err => {
      console.error('登录失败', err)
      util.hideLoading()
      util.showToast('登录失败，请重试')
    })
  },

  // 授权弹窗：取消
  onAuthCancel() {
    this.setData({ showAuthModal: false, tempAvatarUrl: '', tempNickname: '哄哄' })
  },

  // 实际选文件逻辑
  _doChooseFile() {
    const sourceFormat = this.data.sourceKey
    const isImageSource = ['jpg', 'jpeg', 'png'].includes(sourceFormat)

    if (isImageSource) {
      wx.chooseMedia({
        count: 1,
        mediaType: ['image'],
        sourceType: ['album', 'camera'],
        success: (res) => {
          const tempFile = res.tempFiles[0]
          const file = {
            path: tempFile.tempFilePath,
            name: tempFile.tempFilePath.split('/').pop() || `image.${sourceFormat}`,
            size: tempFile.size
          }
          if (file.size > 10 * 1024 * 1024) {
            util.showToast('文件大小不能超过 10MB')
            return
          }
          const estimatedCredits = this._calcCredits(file.size)
          const { creditBalance, freeConversionsLeft } = this.data

          if (freeConversionsLeft > 0) {
            this._setFile(file, estimatedCredits)
            return
          }
          if (creditBalance < estimatedCredits) {
            this.setData({ showCreditModal: true, pendingFile: file })
            return
          }
          this._setFile(file, estimatedCredits)
        },
        fail: (err) => {
          console.error('选择图片失败', err)
          if (err && err.errMsg && err.errMsg.includes('cancel')) return
          util.showToast('选择图片失败，请重试')
        }
      })
      return
    }

    const chooseFile = wx.chooseFile || wx.chooseMessageFile
    if (!chooseFile) {
      util.showToast('当前微信版本不支持选择文件')
      return
    }

    const options = {
      count: 1,
      type: wx.chooseFile ? 'all' : 'file',
      success: (res) => {
        const file = res.tempFiles[0]
        if (!this._validateFileExt(file.name)) {
          return
        }
        if (file.size > 10 * 1024 * 1024) {
          util.showToast('文件大小不能超过 10MB')
          return
        }
        const estimatedCredits = this._calcCredits(file.size)
        const { creditBalance, freeConversionsLeft } = this.data

        if (freeConversionsLeft > 0) {
          this._setFile(file, estimatedCredits)
          return
        }
        if (creditBalance < estimatedCredits) {
          this.setData({ showCreditModal: true, pendingFile: file })
          return
        }
        this._setFile(file, estimatedCredits)
      },
      fail: (err) => {
        console.error('选择文件失败', err)
        if (err && err.errMsg && err.errMsg.includes('cancel')) return
        util.showToast('选择文件失败，请重试')
      }
    }

    chooseFile(options)
  },

  // 积分弹窗：看广告
  onWatchAd() {
    this.setData({ adWatching: true })
    util.showLoading('加载广告中...')
    setTimeout(() => {
      util.hideLoading()
      const userId = app.globalData.userId
      api.getAdReward(userId).then(res => {
        this.setData({ adWatching: false, creditBalance: res.new_balance })
        util.showToast('+2 积分', 'success')
        // 刷新后检查是否够用，够则自动继续
        const { pendingFile } = this.data
        if (pendingFile) {
          const estimatedCredits = this._calcCredits(pendingFile.size)
          if (res.new_balance >= estimatedCredits) {
            this.setData({ showCreditModal: false })
            this._setFile(pendingFile, estimatedCredits)
            this.setData({ pendingFile: null })
          }
        }
      }).catch(() => {
        this.setData({ adWatching: false })
        util.showToast('获取奖励失败，请重试')
      })
    }, 1500)
  },

  // 积分弹窗：去充值
  onGoRecharge() {
    this.setData({ showCreditModal: false })
    wx.switchTab({ url: '/pages/credits/credits' })
  },

  // 积分弹窗：关闭
  onCreditModalClose() {
    this.setData({ showCreditModal: false, pendingFile: null })
  },

  // 校验所选文件扩展名是否匹配当前转换入口的源格式
  // 返回 true 表示通过；不通过会弹提示并返回 false
  _validateFileExt(fileName) {
    const source = this.data.sourceKey
    // 每个源格式允许的扩展名（含常见别名）
    const allowMap = {
      md: ['md', 'markdown'],
      doc: ['doc'],
      docx: ['docx'],
      pdf: ['pdf'],
      jpg: ['jpg', 'jpeg'],
      jpeg: ['jpg', 'jpeg'],
      png: ['png'],
      svg: ['svg'],
      txt: ['txt'],
      html: ['html', 'htm']
    }
    const allow = allowMap[source] || [source]
    const dot = (fileName || '').lastIndexOf('.')
    const ext = dot >= 0 ? fileName.slice(dot + 1).toLowerCase() : ''

    if (!ext) {
      util.showToast('无法识别文件格式，请上传 ' + this.data.sourceFormat + ' 文件')
      return false
    }
    if (allow.indexOf(ext) === -1) {
      util.showToast('请上传 ' + this.data.sourceFormat + ' 文件')
      return false
    }
    return true
  },

  _setFile(file, estimatedCredits) {
    this.setData({
      fileInfo: {
        path: file.path,
        file_name: file.name,
        file_size: file.size
      },
      fileSize: util.formatFileSize(file.size),
      estimatedCredits
    })
  },

  _calcCredits(fileSize) {
    const source = this.data.sourceKey
    const target = this.data.targetKey
    const lowCostPairs = ['md-txt', 'txt-md', 'md-html', 'html-md']
    const mediumCostPairs = ['md-docx', 'md-pdf', 'docx-txt', 'docx-pdf', 'doc-docx', 'pdf-docx', 'jpg-pdf', 'jpeg-pdf', 'png-pdf', 'jpg-docx', 'jpeg-docx', 'png-docx', 'svg-png']
    const pair = `${source}-${target}`
    let base = 5
    if (lowCostPairs.includes(pair)) base = 1
    else if (mediumCostPairs.includes(pair)) base = 2
    const fileSizeMB = fileSize / (1024 * 1024)
    return base + (fileSizeMB > 2 ? Math.ceil((fileSizeMB - 2) / 2) : 0)
  },

  _getUtf8ByteLength(text) {
    let length = 0
    for (let i = 0; i < text.length; i++) {
      const code = text.charCodeAt(i)
      if (code <= 0x7F) {
        length += 1
      } else if (code <= 0x7FF) {
        length += 2
      } else if (code >= 0xD800 && code <= 0xDBFF) {
        length += 4
        i += 1
      } else {
        length += 3
      }
    }
    return length
  },

  removeFile() {
    this.setData({ fileInfo: null, fileSize: '', estimatedCredits: 0 })
  },

  startConvert() {
    const { inputMode, mdText, creditBalance, estimatedCredits, freeConversionsLeft } = this.data

    if (inputMode === 'text' && !mdText.trim()) {
      util.showToast(this.data.isMdSource ? '请输入 Markdown 内容' : '请粘贴 SVG 代码')
      return
    }

    if (freeConversionsLeft <= 0 && creditBalance < estimatedCredits) {
      wx.showModal({
        title: '积分不足',
        content: '您的积分不足，去领取积分后再来转换吧！',
        confirmText: '去领取',
        success: (res) => {
          if (res.confirm) wx.switchTab({ url: '/pages/credits/credits' })
        }
      })
      return
    }

    this.setData({ converting: true })
    const userId = app.globalData.userId

    if (inputMode === 'text') {
      util.showLoading('开始转换...')
      api.convertFromText(userId, mdText, this.data.targetKey, this.data.sourceKey).then(convertRes => {
        util.hideLoading()
        this.setData({
          taskId: convertRes.task_id,
          status: 'processing',
          statusText: '转换中...',
          statusIcon: '⏳'
        })
        this.startProgress()
        this.startPolling()
      }).catch(err => {
        util.hideLoading()
        util.showToast('转换失败：' + (err.data && err.data.detail || err.errMsg || '未知错误'))
        this.setData({ converting: false })
      })
      return
    }

    util.showLoading('上传文件中...')
    api.uploadFile(userId, this.data.fileInfo.path).then(uploadRes => {
      util.showLoading('开始转换...')
      return api.executeConvert(userId, this.data.sourceKey, this.data.targetKey, uploadRes.file_id)
    }).then(convertRes => {
      util.hideLoading()
      this.setData({
        taskId: convertRes.task_id,
        status: 'processing',
        statusText: '转换中...',
        statusIcon: '⏳'
      })
      this.startProgress()
      this.startPolling()
    }).catch(err => {
      util.hideLoading()
      util.showToast('转换失败：' + (err.data && err.data.detail || err.errMsg || '未知错误'))
      this.setData({ converting: false })
    })
  },

  // 启动前端模拟进度条：平滑爬升，接近终点放缓，永不自动到 100%
  startProgress() {
    if (this.data.progressTimer) clearInterval(this.data.progressTimer)
    this.setData({ progress: 5 })
    const progressTimer = setInterval(() => {
      const cur = this.data.progress
      // 越接近 95% 步进越小，营造“快完成但还在处理”的真实感
      let step
      if (cur < 60) step = 4
      else if (cur < 85) step = 1.5
      else step = 0.4
      const next = Math.min(95, cur + step)
      this.setData({ progress: Math.round(next) })
    }, 400)
    this.setData({ progressTimer })
  },

  // 完成时把进度补满到 100%，再停掉定时器
  finishProgress() {
    if (this.data.progressTimer) {
      clearInterval(this.data.progressTimer)
      this.setData({ progressTimer: null })
    }
    this.setData({ progress: 100 })
  },

  stopProgress() {
    if (this.data.progressTimer) {
      clearInterval(this.data.progressTimer)
      this.setData({ progressTimer: null })
    }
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
        this.finishProgress()
        this.setData({
          status: 'completed',
          statusText: '转换完成',
          statusIcon: '✓',
          progress: 100,
          resultFileId: res.result_file_id,
          downloadUrl: res.download_url,
          previewTempFilePath: '',
          previewFileType: '',
          predownloadStatus: 'loading',
          converting: false
        })
        this.loadUserStatus()
        this.predownloadFile()
      } else if (res.status === 'failed') {
        clearInterval(this.data.pollTimer)
        this.stopProgress()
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

  _downloadConvertedFile() {
    const fileId = this.data.resultFileId || this.data.downloadUrl.split('/').pop()
    const targetFormat = this.data.targetKey === 'jpeg' ? 'jpg' : this.data.targetKey
    const fileName = `converted.${targetFormat}`
    const cachedPath = this.data.previewTempFilePath
    if (cachedPath && this.data.previewFileType === targetFormat) {
      return Promise.resolve({ tempFilePath: cachedPath, targetFormat, fileName, fromCache: true })
    }

    util.showLoading('下载中...')
    return new Promise((resolve, reject) => {
      wx.downloadFile({
        url: api.getDownloadUrl(fileId, fileName),
        success: (res) => {
          util.hideLoading()
          if (res.statusCode === 200) {
            resolve({ tempFilePath: res.tempFilePath, targetFormat, fileName })
          } else {
            reject({ stage: 'download', message: `下载失败：HTTP ${res.statusCode}`, detail: res })
          }
        },
        fail: (err) => {
          util.hideLoading()
          reject({ stage: 'download', message: err.errMsg || '下载失败', detail: err })
        }
      })
    })
  },

  predownloadFile() {
    const fileId = this.data.resultFileId || this.data.downloadUrl.split('/').pop()
    const targetFormat = this.data.targetKey === 'jpeg' ? 'jpg' : this.data.targetKey
    const fileName = `converted.${targetFormat}`
    if (!fileId) return

    wx.downloadFile({
      url: api.getDownloadUrl(fileId, fileName),
      success: (res) => {
        if (res.statusCode === 200) {
          this.setData({
            previewTempFilePath: res.tempFilePath,
            previewFileType: targetFormat,
            predownloadStatus: 'ready'
          })
        } else {
          this.setData({ predownloadStatus: 'failed' })
        }
      },
      fail: (err) => {
        console.error('预下载文件失败', err)
        this.setData({ predownloadStatus: 'failed' })
      }
    })
  },

  previewFile() {
    this._downloadConvertedFile().then(({ tempFilePath, targetFormat, fromCache }) => {
      util.showToast(fromCache ? '正在打开' : '下载完成，正在打开', 'success')
      wx.openDocument({
        filePath: tempFilePath,
        fileType: targetFormat,
        showMenu: true,
        success: () => util.showToast('文件已打开', 'success'),
        fail: (err) => {
          console.error('预览文件失败', err, { tempFilePath, targetFormat })
          wx.showModal({
            title: '预览失败',
            content: err.errMsg || '文件已经下载成功，但微信无法打开预览。请在历史记录里重试，或重新转换后再打开。',
            showCancel: false
          })
        }
      })
    }).catch(err => {
      console.error('下载文件失败', err)
      wx.showModal({
        title: '下载失败',
        content: err.message || err.errMsg || '请检查网络后重试',
        showCancel: false
      })
    })
  },

  convertAgain() {
    if (this.data.pollTimer) clearInterval(this.data.pollTimer)
    this.stopProgress()
    this.setData({
      fileInfo: null, fileSize: '', estimatedCredits: 0,
      mdText: '', hasMdText: false,
      converting: false, taskId: '', status: '',
      progress: 0,
      resultFileId: '', downloadUrl: '',
      previewTempFilePath: '', previewFileType: '', predownloadStatus: '',
      errorMessage: '', pollTimer: null
    })
  }
})
