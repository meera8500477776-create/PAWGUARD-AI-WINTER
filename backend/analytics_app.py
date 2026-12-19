from backend.realtime_app import app
from backend.analytics import router
app.include_router(router)
