from fastapi import APIRouter
from backend.api import trigger, dashboard

router = APIRouter()

router.include_router(trigger.router, prefix="/trigger", tags=["Trigger Tasks"])
router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
