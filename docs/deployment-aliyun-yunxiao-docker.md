# 阿里云 ECS + 云效 + Docker 部署

## 架构

云效从 Git 仓库构建后端镜像并推送至阿里云容器镜像服务（ACR）。ECS 从 ACR 拉取镜像，Docker Compose 运行 FastAPI，Nginx 对外提供 HTTPS API。MySQL 应使用 RDS 内网地址，上传文件保存在 ECS 的 `/opt/format-conversion/uploads`。

> 当前 `Word -> PDF` 与 `DOC -> DOCX` 依赖 Windows Microsoft Word COM，不能运行在 Linux Docker 容器中。其余转换功能可运行。需要这两项时，另建 Windows ECS 转换服务。

## 首次准备

1. 在 ACR 创建私有命名空间与仓库 `format-conversion`。后端基础镜像固定为阿里云官方 Alibaba Cloud Linux 3 镜像 `alibaba-cloud-linux-3-registry.cn-hangzhou.cr.aliyuncs.com/alinux3/python:3.11.1`，无需导入 Docker Hub 基础镜像。
2. 在 RDS 创建数据库和最小权限账号。
3. ECS 安装 Docker Engine、Docker Compose plugin 与 Nginx；安全组仅开放 `80`、`443`，不开放 `8000`。
4. 将本仓库的 `docker-compose.yml` 放至 ECS `/opt/format-conversion/docker-compose.yml`，创建目录：

```sh
sudo mkdir -p /opt/format-conversion/backend /opt/format-conversion/uploads
```

5. 在 ECS 创建 `/opt/format-conversion/backend/.env`：

```env
DEBUG=False
DB_HOST=<RDS 内网地址>
DB_PORT=3306
DB_USER=<数据库用户名>
DB_PASSWORD=<数据库密码>
DB_NAME=format_conversion
UPLOAD_DIR=/data/uploads
MAX_FILE_SIZE=52428800
RESULT_EXPIRE_HOURS=24
SERVER_URL=https://api.example.com
WECHAT_APP_ID=<小程序 AppID>
WECHAT_APP_SECRET=<小程序密钥>
WECHAT_MOCK_MODE=False
```

6. 将 `deploy/nginx/format-conversion.conf` 放到 Nginx 配置目录，替换其中的 `api.example.com`，再通过 Certbot 或阿里云证书配置 HTTPS。域名须完成备案，并在微信公众平台登记为合法请求域名。

## 云效流水线

配置以下云效变量：`ACR_REGISTRY`（如 `registry.cn-hangzhou.aliyuncs.com`）、`ACR_NAMESPACE`、`ACR_USERNAME`、`ACR_PASSWORD`、`IMAGE_TAG`。推荐把 `IMAGE_TAG` 设为云效构建号或 Git commit SHA，避免 `latest` 覆盖导致无法回滚。

构建阶段执行：

```sh
chmod +x deploy/ci/build-and-push.sh
IMAGE_TAG="$BUILD_NUMBER" deploy/ci/build-and-push.sh
```

部署阶段使用云效“主机部署”连接 ECS，上传 `docker-compose.yml`，然后执行：

```sh
chmod +x deploy/ci/deploy-on-ecs.sh
IMAGE_REPOSITORY="${ACR_REGISTRY}/${ACR_NAMESPACE}/format-conversion" \
IMAGE_TAG="$BUILD_NUMBER" \
deploy/ci/deploy-on-ecs.sh
```

首次部署后初始化表：

```sh
cd /opt/format-conversion
docker compose run --rm api python -m app.init_db
```

## 小程序配置

发布前把 `miniprogram/app.js` 和 `miniprogram/utils/api.js` 中的内网 HTTP 地址替换为：

```js
apiBase: 'https://api.example.com/api',
serverUrl: 'https://api.example.com'
```

不要把数据库密码、小程序密钥或 ACR 密码提交到仓库。
