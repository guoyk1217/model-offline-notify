from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from backend.database import get_db
from backend.database.models import Platform, Announcement, OfflineModel
from backend.crawler import get_collector
from backend.parser import get_parser
from backend.notifier.dingtalk import notifier

router = APIRouter()

@router.post("/run")
def trigger_scraping(db: Session = Depends(get_db)):
    platforms = db.query(Platform).filter(Platform.is_active == True).all()
    results = []
    
    for platform in platforms:
        try:
            collector = get_collector(platform.type, platform.url)
            raw_content = collector.fetch()
            
            parser = get_parser(platform.name)
            items = parser.parse(raw_content)
            
            new_models_found = []
            last_source_url = platform.url
            
            for item in items:
                last_source_url = item['source_url']
                # 1. Insert announcement if not exists
                announcement = db.query(Announcement).filter(Announcement.source_url == item['source_url']).first()
                if not announcement:
                    announcement = Announcement(
                        platform_id=platform.id,
                        title=item['title'],
                        source_url=item['source_url'],
                        raw_content=item['raw_content'],
                        publish_time=item['publish_time'],
                        parsed=True
                    )
                    db.add(announcement)
                    db.commit()
                    db.refresh(announcement)
                
                # 2. Insert offline models
                for m in item['models']:
                    try:
                        offline_model = OfflineModel(
                            announcement_id=announcement.id,
                            platform_id=platform.id,
                            model_name=m['model_name'],
                            offline_date=m['offline_date']
                        )
                        db.add(offline_model)
                        db.commit()
                        new_models_found.append(offline_model)
                    except IntegrityError:
                        db.rollback() # Model already exists (UniqueConstraint)
            
            # Send Notification for new models
            if new_models_found:
                msg_lines = [f"### 平台：{platform.name}，发现 {len(new_models_found)} 个下线模型！\n"]
                for nm in new_models_found:
                    msg_lines.append(f"- **模型**：{nm.model_name}，**下线时间**：{nm.offline_date}")
                
                msg_lines.append(f"\n[查看公告详情]({last_source_url})")
                
                text = "\n".join(msg_lines)
                title = f"🔔 {platform.name}模型下线通知"
                notifier.send_markdown(title=title, text=text)
            
            results.append({"platform": platform.name, "status": "success", "new_models": len(new_models_found)})
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            results.append({"platform": platform.name, "status": "error", "message": str(e)})
            
    return {"status": "ok", "details": results}
