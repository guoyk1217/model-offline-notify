import os

class Settings:
    DB_TYPE: str = os.getenv("DB_TYPE", "sqlite") # sqlite 或 mysql
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "")
    DB_PASS: str = os.getenv("DB_PASS", "")
    DB_NAME: str = os.getenv("DB_NAME", "model_offline_notify")
    
    DINGTALK_WEBHOOK: str = os.getenv("DINGTALK_WEBHOOK", "")
    
    CRAWLER_INTERVAL_MINUTES: int = int(os.getenv("CRAWLER_INTERVAL_MINUTES", "60"))

    @property
    def DATABASE_URL(self) -> str:
        if self.DB_TYPE == "mysql" or (self.DB_USER and self.DB_PASS):
            return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        # 默认使用本地 SQLite 数据库，实现零配置直接运行
        return "sqlite:///./model_offline.db"

settings = Settings()
