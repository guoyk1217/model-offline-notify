from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.database.models import OfflineModel, Platform

router = APIRouter()

@router.get("/models")
def get_offline_models(db: Session = Depends(get_db)):
    models = db.query(OfflineModel, Platform).join(Platform, OfflineModel.platform_id == Platform.id).order_by(OfflineModel.created_at.desc()).all()
    
    result = []
    for m, p in models:
        result.append({
            "id": m.id,
            "platform_name": p.name,
            "model_name": m.model_name,
            "offline_date": m.offline_date,
            "created_at": m.created_at
        })
    return {"status": "ok", "data": result}
