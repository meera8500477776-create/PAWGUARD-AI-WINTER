from backend.realtime_app import app
from backend.analytics import router
app.include_router(router)

from backend.movement import router as movement_router
app.include_router(movement_router)
