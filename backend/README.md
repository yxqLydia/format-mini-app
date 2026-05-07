# 格式转换服务后端

基于 FastAPI 的文件格式转换服务后端。

## 功能特性

### 第一期核心功能
- Markdown → Word / PDF / TXT / HTML
- PDF → Word / 图片
- 图片 → PDF / 压缩
- Word → PDF / TXT

### 积分系统
- 基础积分计算（根据转换类型）
- 大文件加价（超过2MB每增加2MB加1积分）
- 新用户1次免费转换
- 观看广告获取积分
- 充值购买积分

## 技术栈

- FastAPI - Web 框架
- SQLAlchemy - ORM
- MySQL/PostgreSQL - 数据库
- python-docx - Word 文档处理
- pdf2docx - PDF 转 Word
- PyMuPDF - PDF 处理
- Pillow - 图片处理
- markdown2 - Markdown 处理

## 安装

1. 安装依赖
```bash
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

4. 运行服务
```bash
python -m app.main
# 或使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API 文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 主要 API 接口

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

## 项目结构

```
backend/
├── app/
│   ├── api/              # API 路由
│   │   ├── auth.py
│   │   ├── credits.py
│   │   ├── convert.py
│   │   └── files.py
│   ├── core/             # 核心模块
│   │   ├── database.py
│   │   └── convert_engine.py
│   ├── models/           # 数据模型
│   │   ├── user.py
│   │   ├── credit.py
│   │   ├── task.py
│   │   └── file.py
│   ├── processors/       # 格式处理器
│   │   ├── markdown_processor.py
│   │   ├── pdf_processor.py
│   │   ├── word_processor.py
│   │   ├── image_processor.py
│   │   └── registry.py
│   ├── schemas/          # Pydantic 模型
│   ├── services/         # 业务逻辑
│   │   ├── user_service.py
│   │   ├── credit_service.py
│   │   ├── convert_service.py
│   │   ├── file_service.py
│   │   └── task_processor.py
│   ├── config.py         # 配置
│   ├── init_db.py        # 数据库初始化
│   └── main.py           # 应用入口
├── tests/                # 测试
├── requirements.txt      # 依赖
└── README.md
```

## 开发说明

### 添加新的格式转换

1. 在 `app/processors/` 创建新的处理器类，继承 `BaseProcessor`
2. 实现 `validate_input()` 和 `convert()` 方法
3. 在 `app/processors/registry.py` 注册处理器

### 积分计算规则

- 低成本转换（1积分）: MD↔TXT, MD↔HTML
- 中成本转换（2积分）: MD→Word/PDF, 图片→PDF, Word→TXT/PDF
- 高成本转换（5积分）: PDF→Word/Excel/PPT

大文件加价：超过2MB后每增加2MB加1积分

## 注意事项

- Word 转 PDF 功能在 Windows 上需要安装 Microsoft Word
- 转换结果文件24小时后自动清理
- 最大上传文件大小：50MB
