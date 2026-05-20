import time
from sqlalchemy.exc import OperationalError
from backend.database.models import Platform, Announcement, OfflineModel
from backend.database.session import Base, engine, SessionLocal, get_db

def init_db():
    # 增加数据库连接重试逻辑（最长等待 30 秒），解决 Docker 启动时 MySQL 初始化较慢导致的报错问题
    retries = 15
    while retries > 0:
        try:
            Base.metadata.create_all(bind=engine)
            break
        except OperationalError as e:
            retries -= 1
            if retries == 0:
                print("Database connection failed after multiple retries.")
                raise e
            print(f"Database not ready yet, retrying in 2 seconds... ({retries} retries left)")
            time.sleep(2)
            
    db = SessionLocal()
    try:
        # Seed default platforms if empty
        if db.query(Platform).count() == 0:
            p1 = Platform(name="百炼", url="https://www.aliyun.com/rss/notice/zh.xml", type="rss", is_active=True)
            p2 = Platform(name="豆包", url="https://www.volcengine.com/docs/82379/1350667?lang=zh", type="html", is_active=True)
            db.add_all([p1, p2])
            db.commit()
    finally:
        db.close()
