# 格式转换微信小程序

一站式文件格式转换服务，支持 30+ 种文档格式互转。

## 项目概述

本项目是一个基于微信小程序的文件格式转换 SaaS 产品，提供 Markdown、PDF、Word、图片等多种格式的互相转换功能。

### 核心功能

**第一期（已实现）**
- Markdown → Word / PDF / TXT / HTML
- PDF → Word / 图片
- 图片 → PDF / 压缩
- Word → PDF / TXT

**第二期（规划中）**
- PDF → Excel / PPT / PNG/JPG / CSV / HTML
- PDF 加水印 / 去水印 / 加密 / 解密
- Word → 图片 / PPT / MD
- Excel → TXT / MD / Word / CSV / PDF
- PPT → PDF

**第三期（规划中）**
- 图片 → Word / 加水印
- TXT → Word / PDF
- 所有格式间的完整互转矩阵

### 积分系统

- 新用户注册：1次免费转换
- 观看广告：2积分/次
- 充值购买：1元 = 10积分

**积分计算规则**
- 低成本转换（1积分）：MD↔TXT, MD↔HTML
- 中成本转换（2积分）：MD→Word/PDF, 图片→PDF, Word→TXT/PDF
- 高成本转换（5积分）：PDF→Word/Excel/PPT
- 大文件加价：超过2MB后每增加2MB加1积分

## 技术架构

```
微信小程序端 → REST API → Python 后端 (FastAPI) → 统一转换引擎 → 各类处理器模块
                                                              ↓
                                                    文件存储 + 数据库 (MySQL)
```

### 后端技术栈

- **Web 框架**: FastAPI
- **数据库**: MySQL + SQLAlchemy ORM
- **文档处理**: python-docx, pdf2docx, PyMuPDF, pdfplumber
- **图片处理**: Pillow, img2pdf
- **Markdown**: markdown2
- **Excel**: openpyxl

### 前端技术栈

- 微信小程序原生框架
- 功能导向 UI 设计

## 项目结构

```
formatConversion/
├── backend/              # 后端服务
│   ├── app/
│   │   ├── api/         # API 路由
│   │   ├── core/        # 核心模块（转换引擎、数据库）
│   │   ├── models/      # 数据模型
│   │   ├── processors/  # 格式处理器
│   │   ├── schemas/     # Pydantic 模型
│   │   ├── services/    # 业务逻辑
│   │   └── main.py      # 应用入口
│   ├── requirements.txt
│   └── README.md
├── miniprogram/         # 微信小程序（待开发）
└── docs/                # 设计文档
    └── superpowers/specs/
        └── 2026-04-17-format-conversion-design.md
```

## 快速开始

### 后端服务

1. 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库等信息
```

3. 初始化数据库
```bash
python -m app.init_db
```

4. 启动服务
```bash
# 使用启动脚本
./start.sh

# 或直接使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

5. 访问 API 文档
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 微信小程序

（待开发）

## API 接口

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

## 数据模型

### 核心数据表
- **users** - 用户信息、积分余额、免费次数、会员等级
- **credit_logs** - 积分变动记录
- **convert_tasks** - 转换任务记录
- **files** - 文件存储记录

## 开发计划

- [x] 后端基础架构
- [x] 用户认证系统
- [x] 积分系统
- [x] 文件上传和管理
- [x] 转换引擎核心
- [x] 第一期格式处理器
- [ ] 微信小程序开发
- [ ] 第二期格式处理器
- [ ] 第三期格式处理器
- [ ] 性能优化和测试

## 文件限制

- 最大上传文件：50MB
- 转换结果保留：24小时后自动清理

## 注意事项

- Word 转 PDF 功能在 Windows 上需要安装 Microsoft Word
- 部分格式转换可能需要额外的系统依赖
- 建议在生产环境使用 Nginx 作为反向代理

## 许可证

MIT License
