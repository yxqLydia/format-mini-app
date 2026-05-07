# 快速开始指南

## 环境要求

- Python 3.8+
- MySQL 5.7+ 或 PostgreSQL
- pip

## 安装步骤

### 1. 克隆项目

```bash
cd formatConversion/backend
```

### 2. 创建虚拟环境（推荐）

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置数据库

创建数据库：
```sql
CREATE DATABASE format_conversion CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，修改数据库配置：
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=format_conversion
```

### 6. 初始化数据库

```bash
python -m app.init_db
```

### 7. 启动服务

```bash
# 方式1：使用启动脚本
./start.sh

# 方式2：直接使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 方式3：使用 Python 运行
python -m app.main
```

### 8. 访问 API 文档

打开浏览器访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 测试 API

### 1. 用户登录

```bash
curl -X POST "http://localhost:8000/api/auth/login?code=test123&nickname=测试用户"
```

返回示例：
```json
{
  "id": 1,
  "openid": "mock_openid_test123",
  "nickname": "测试用户",
  "credit_balance": 0,
  "free_conversions_left": 1
}
```

### 2. 查看支持的转换类型

```bash
curl "http://localhost:8000/api/convert/types"
```

### 3. 上传文件

```bash
curl -X POST "http://localhost:8000/api/convert/upload?user_id=1" \
  -F "file=@test.md"
```

### 4. 执行转换

```bash
curl -X POST "http://localhost:8000/api/convert/execute?user_id=1" \
  -H "Content-Type: application/json" \
  -d '{
    "source_format": "md",
    "target_format": "docx",
    "file_id": "your-file-id"
  }'
```

### 5. 查询转换结果

```bash
curl "http://localhost:8000/api/convert/result/{task_id}"
```

### 6. 下载文件

```bash
curl "http://localhost:8000/api/files/download/{file_id}" -o result.docx
```

## 常见问题

### 1. 依赖安装失败

某些依赖可能需要系统级别的库支持：

**Ubuntu/Debian:**
```bash
sudo apt-get install python3-dev libmysqlclient-dev
```

**CentOS/RHEL:**
```bash
sudo yum install python3-devel mysql-devel
```

### 2. Word 转 PDF 失败

Word 转 PDF 功能在 Windows 上需要安装 Microsoft Word。

在 Linux 上可以使用 LibreOffice：
```bash
sudo apt-get install libreoffice
```

### 3. 数据库连接失败

检查：
- 数据库服务是否启动
- `.env` 文件中的数据库配置是否正确
- 数据库用户是否有足够的权限

### 4. 文件上传失败

确保 `uploads` 目录存在且有写入权限：
```bash
mkdir -p uploads
chmod 755 uploads
```

## 开发模式

启用调试模式，在 `.env` 中设置：
```
DEBUG=True
```

查看详细日志：
```bash
uvicorn app.main:app --reload --log-level debug
```

## 生产部署

1. 关闭调试模式：`DEBUG=False`
2. 使用 Gunicorn + Uvicorn workers：
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

3. 配置 Nginx 反向代理
4. 设置定时任务清理过期文件

## 下一步

- 查看完整 API 文档：http://localhost:8000/docs
- 阅读设计文档：`docs/superpowers/specs/2026-04-17-format-conversion-design.md`
- 开发微信小程序前端
