#!/bin/bash

echo "正在启动格式转换服务..."

if [ ! -d "uploads" ]; then
    echo "创建上传目录..."
    mkdir uploads
fi

if [ ! -f ".env" ]; then
    echo "未找到 .env 文件，请先配置环境变量"
    echo "可以复制 .env.example 并修改配置"
    exit 1
fi

echo "启动服务..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
