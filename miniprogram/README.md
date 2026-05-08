# 格式转换微信小程序

## 项目结构

```
miniprogram/
├── pages/              # 页面
│   ├── index/         # 首页（功能分类入口）
│   ├── convert/       # 转换操作页
│   ├── credits/       # 积分/会员页
│   ├── history/       # 历史记录页
│   └── profile/       # 个人中心页
├── utils/             # 工具类
│   ├── api.js        # API 接口封装
│   └── util.js       # 工具函数
├── components/        # 自定义组件（预留）
├── images/           # 图片资源（需要添加）
├── app.js            # 小程序入口
├── app.json          # 小程序配置
├── app.wxss          # 全局样式
├── sitemap.json      # 搜索配置
└── project.config.json  # 项目配置

## 功能页面

### 1. 首页（index）
- 按格式类型分组展示转换功能
- Markdown 区、PDF 区、Word 区、图片区
- 显示用户积分余额和免费次数
- 点击转换类型进入转换操作页

### 2. 转换操作页（convert）
- 显示源格式和目标格式
- 文件上传（最大 50MB）
- 积分预估和余额检查
- 转换进度显示
- 转换结果下载

### 3. 积分/会员页（credits）
- 积分余额展示
- 观看广告获取积分（2积分/次）
- 充值购买积分（1元=10积分）
- 积分变动历史记录

### 4. 历史记录页（history）
- 转换历史列表
- 显示转换状态（等待中/转换中/已完成/失败）
- 支持重新下载已转换文件
- 支持再次转换

### 5. 个人中心页（profile）
- 用户信息展示
- 积分余额和免费次数
- 快捷充值入口
- 功能菜单（历史、积分、关于、反馈）

## 开发指南

### 1. 配置后端 API 地址

编辑 `utils/api.js`，修改 `API_BASE` 为你的后端地址：

```javascript
const API_BASE = 'http://your-backend-url/api'
```

### 2. 配置小程序 AppID

编辑 `project.config.json`，修改 `appid`：

```json
{
  "appid": "your-appid"
}
```

### 3. 添加图标资源

在 `images/` 目录下添加以下图标（建议尺寸 81x81px）：

- `home.png` / `home-active.png` - 首页图标
- `history.png` / `history-active.png` - 历史图标
- `credits.png` / `credits-active.png` - 积分图标
- `profile.png` / `profile-active.png` - 我的图标
- `default-avatar.png` - 默认头像

### 4. 导入项目

1. 打开微信开发者工具
2. 选择"导入项目"
3. 选择 `miniprogram` 目录
4. 填入 AppID
5. 点击"导入"

### 5. 本地调试

1. 在微信开发者工具中打开项目
2. 点击"编译"
3. 在模拟器中测试功能

注意：本地调试时需要：
- 勾选"不校验合法域名"
- 确保后端服务已启动

## API 接口说明

### 用户认证
- `POST /api/auth/login` - 微信登录
- `GET /api/auth/profile` - 获取用户信息

### 积分系统
- `GET /api/credits/balance` - 查询积分余额
- `POST /api/credits/recharge` - 充值积分
- `POST /api/credits/ad-reward` - 观看广告获取积分
- `GET /api/credits/history` - 积分变动记录

### 文件转换
- `GET /api/convert/types` - 获取支持的转换类型
- `POST /api/convert/upload` - 上传文件
- `POST /api/convert/execute` - 执行转换
- `GET /api/convert/result/{task_id}` - 获取转换结果
- `GET /api/convert/history` - 转换历史

### 文件下载
- `GET /api/files/download/{file_id}` - 下载文件

## 注意事项

1. **网络请求域名配置**
   - 在小程序后台配置服务器域名
   - 添加后端 API 域名到 request 合法域名
   - 添加文件下载域名到 downloadFile 合法域名

2. **文件上传限制**
   - 单个文件最大 50MB
   - 支持的格式：md, pdf, docx, jpg, png 等

3. **积分系统**
   - 新用户注册赠送 1 次免费转换
   - 观看广告获得 2 积分
   - 充值比例：1元 = 10积分

4. **转换结果保留时间**
   - 转换结果保留 24 小时
   - 超时后自动清理

## 待完成功能

- [ ] 添加图标资源
- [ ] 集成真实微信登录
- [ ] 集成微信支付
- [ ] 集成激励视频广告
- [ ] 添加分享功能
- [ ] 添加客服功能
- [ ] 性能优化

## 发布流程

1. 完善功能和测试
2. 配置服务器域名
3. 上传代码到微信后台
4. 提交审核
5. 审核通过后发布

## 技术支持

如有问题，请查看：
- 微信小程序官方文档：https://developers.weixin.qq.com/miniprogram/dev/
- 后端 API 文档：http://localhost:8000/docs
