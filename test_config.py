from app.core.config import settings

print(f"DB_HOST: {settings.DB_HOST}")
print(f"DB_USER: {settings.DB_USER}")
print(f"DB_PASSWORD: {settings.DB_PASSWORD}")  # 确认密码已正确读取
print(f"SYNC_DATABASE_URL: {settings.SYNC_DATABASE_URL}")