const app = getApp()

Page({
  data: {
    activeTab: 'hot',
    hotTools: [
      { source: 'pdf', target: 'docx', name: 'PDF → Word', icon: '📝' },
      { source: 'docx', target: 'pdf', name: 'Word → PDF', icon: '🔄' },
      { source: 'doc', target: 'docx', name: 'DOC → DOCX', icon: '📃' },
      { source: 'md', target: 'pdf', name: 'MD → PDF', icon: '📄' },
      { source: 'md', target: 'docx', name: 'MD → Word', icon: '📘' },
      { source: 'jpg', target: 'pdf', name: '图片 → PDF', icon: '🖼️' },
      { source: 'svg', target: 'png', name: 'SVG → PNG', icon: '🎨' },
      { source: 'md', target: 'html', name: 'MD → HTML', icon: '🌐' },
      { source: 'pdf', target: 'jpg', name: 'PDF → 图片', icon: '🖼️' }
    ],
    categories: [
      {
        name: 'Markdown 工具',
        icon: '✏️',
        color: '#7C6AF7',
        bgColor: '#F0EEFF',
        tools: [
          { source: 'md', target: 'pdf', name: 'MD → PDF' },
          { source: 'md', target: 'docx', name: 'MD → Word' },
          { source: 'md', target: 'txt', name: 'MD → TXT' },
          { source: 'md', target: 'html', name: 'MD → HTML' }
        ]
      },
      {
        name: 'Word 工具',
        icon: '📘',
        color: '#4A90D9',
        bgColor: '#EEF5FC',
        tools: [
          { source: 'doc', target: 'docx', name: 'DOC → DOCX' },
          { source: 'docx', target: 'pdf', name: 'Word → PDF' },
          { source: 'docx', target: 'txt', name: 'Word → TXT' }
        ]
      },
      {
        name: 'PDF 工具',
        icon: '📄',
        color: '#F76A6A',
        bgColor: '#FFF0F0',
        tools: [
          { source: 'pdf', target: 'docx', name: 'PDF → Word' },
          { source: 'pdf', target: 'jpg', name: 'PDF → 图片' }
        ]
      },
      {
        name: '转为 PDF',
        icon: '🔄',
        color: '#F7A23A',
        bgColor: '#FFF7EC',
        tools: [
          { source: 'docx', target: 'pdf', name: 'Word → PDF' },
          { source: 'jpg', target: 'pdf', name: 'JPG → PDF' },
          { source: 'png', target: 'pdf', name: 'PNG → PDF' }
        ]
      },
      {
        name: '图片工具',
        icon: '🖼️',
        color: '#3AC9A2',
        bgColor: '#EDFAF6',
        tools: [
          { source: 'jpg', target: 'pdf', name: 'JPG → PDF' },
          { source: 'png', target: 'pdf', name: 'PNG → PDF' },
          { source: 'svg', target: 'png', name: 'SVG → PNG' }
        ]
      }
    ]
  },

  switchTab(e) {
    this.setData({ activeTab: e.currentTarget.dataset.tab })
  },

  goConvert(e) {
    const { source, target } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/convert/convert?source=${source}&target=${target}`
    })
  },

  onShareAppMessage() {
    const code = (app.globalData.userInfo && app.globalData.userInfo.invite_code) || ''
    return {
      title: '圆圆转换器 · 文档格式一键转换',
      path: code ? `/pages/index/index?invite_code=${code}` : '/pages/index/index'
    }
  },

  onShareTimeline() {
    const code = (app.globalData.userInfo && app.globalData.userInfo.invite_code) || ''
    return {
      title: '圆圆转换器 · 文档格式一键转换',
      query: code ? `invite_code=${code}` : ''
    }
  }
})
