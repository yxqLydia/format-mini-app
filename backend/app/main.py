from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import auth, credits, convert, files
from app.processors.registry import register_all_processors

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册所有格式处理器
register_all_processors()

# 注册路由
app.include_router(auth.router)
app.include_router(credits.router)
app.include_router(convert.router)
app.include_router(files.router)


@app.get("/")
async def root():
    return {"message": "格式转换服务 API", "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)