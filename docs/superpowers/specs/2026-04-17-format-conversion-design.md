# 格式转换微信小程序 — 设计文档

> 日期: 2026-04-17
> 状态: 已审批

## 项目概述

### 问题
大量用户使用 AI 工具生成内容，复制到 Word、TXT 等文档时 Markdown 格式标记无法正确渲染，导致排版混乱。此外，PDF转Word、图片转PDF等格式转换需求普遍存在，但现有工具要么收费高、要么体验差。

### 定位
面向公众的 SaaS 产品，提供一站式格式转换服务，覆盖 30+ 种文档格式互转。

### 解决方案
微信小程序 + Python 后端服务，统一转换引擎架构，分期开发。

## 技术架构

### 整体架构
```
微信小程序端 → REST API → Python 后端 (FastAPI) → 统一转换引擎 → 各类处理器模块
                                                              ↓
                                                    文件存储 (OSS) + 数据库 (MySQL/PostgreSQL)
```

### 前端：微信小程序
- 原生小程序框架开发
- 功能导向 UI 风格，色彩丰富，分区明确

### 后端：Python FastAPI
- 自建后端服务处理所有转换逻辑
- 统一转换引擎，策略模式管理各格式处理器

### 转换引擎设计
```
ConvertEngine
  ├── registry: 格式映射表 (source_format → target_format → processor)
  ├── processors:
  │     ├── MarkdownProcessor (markdown2, python-docx)
  │     ├── PdfProcessor (pdf2docx, PyMuPDF, pdfplumber)
  │     ├── WordProcessor (python-docx, docx2pdf)
  │     ├── ImageProcessor (Pillow, img2pdf)
  │     └── ExcelProcessor (openpyxl)
  ├── pipeline: 转换流程 (验证→读取→处理→输出→质检)
  └── task_queue: 异步任务队列
```

新增格式只需添加对应的处理器模块，注册到引擎即可。

## 页面结构

### 小程序核心页面

1. **首页** — 功能分类入口，按格式类型分组展示（Markdown区、PDF区、图片区等），功能导向风格
2. **转换操作页** — 选择源格式→上传文件→选择目标格式→预估积分→确认→开始转换→下载结果
3. **积分/会员页** — 积分余额详情、充值入口、观看广告获取积分、会员等级、积分变动记录
4. **历史记录页** — 转换历史列表，支持重新下载已转换的文件
5. **个人中心** — 用户信息、积分余额展示、充值按钮、设置、反馈入口

> 注：个人中心也展示积分余额和充值按钮，方便用户在任何页面都能快速查看和补充积分。

## 后端 API 设计

### 用户认证
- `POST /api/auth/login` — 微信登录 (openid 绑定)
- `GET /api/user/profile` — 获取用户信息、积分余额

### 积分系统
- `GET /api/credits/balance` — 查询积分余额
- `POST /api/credits/recharge` — 充值积分
- `POST /api/credits/ad-reward` — 观看广告获取积分
- `GET /api/credits/history` — 积分变动记录

### 文件转换
- `GET /api/convert/types` — 获取支持的转换类型列表
- `POST /api/convert/upload` — 上传源文件
- `POST /api/convert/execute` — 执行转换 (source_format, target_format, file_id)
- `GET /api/convert/result/{task_id}` — 获取转换结果/下载链接
- `GET /api/convert/history` — 转换历史记录

### 转换流程
异步任务模式：上传→排队→后台处理→通知结果。转换前先显示预估积分，用户确认后才执行扣费。

## 变现系统

### 积分规则

**计算公式**: `总积分 = 基础积分 + 大文件加价`

基础积分（文件 ≤ 2MB）：
- 低成本转换 (MD→TXT, TXT→MD 等): 1积分
- 中成本转换 (MD→Word/PDF, 图片→PDF 等): 2积分
- 高成本转换 (PDF→Word, PDF→Excel 等): 5积分

大文件加价: 超过2MB后每增加2MB加1积分

示例: 5MB的PDF转Word = 5(基础) + 2(加价) = 7积分

### 积分获取
- 新用户注册: 自动获得1次免费转换机会
- 观看激励视频广告: 2积分/次
- 充值购买: 1元 = 10积分

### 广告位
- 开屏广告
- 页面底部 banner 广告
- 激励视频广告 (换取积分)

### 积分消耗确认
转换前显示预估积分，用户确认后执行扣费。

## 文件限制

- 最大上传文件: 50MB
- 转换结果保留: 24小时后自动清理

## 数据模型

### 核心数据表
- **users** — openid, 昵称, 积分余额, 免费次数剩余(新用户1次), 会员等级
- **credits_log** — 积分变动记录, 变动类型(充值/消费/广告奖励), 变动金额
- **convert_tasks** — 任务ID, 用户ID, 源文件, 目标格式, 状态, 积分消耗, 创建时间
- **files** — 文件ID, 存储路径, 文件大小, 过期时间

## 功能分期规划

### 第一期（首批核心功能）
- MD → Word / PDF / TXT / HTML
- PDF → Word / 图片
- 图片 → PDF / 压缩
- Word → PDF / TXT

### 第二期（扩展功能）
- PDF → Excel / PPT / PNG/JPG / CSV / HTML
- PDF 加水印 / 去水印 / 加密 / 解密
- Word → 图片 / PPT / MD
- Excel → TXT / MD / Word / CSV / PDF
- PPT → PDF

### 第三期（完善功能）
- 图片 → Word / 加水印
- TXT → Word / PDF
- 所有格式间的完整互转矩阵