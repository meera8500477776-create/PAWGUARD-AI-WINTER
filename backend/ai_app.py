from backend.report_app import app
from backend.ai import router
app.include_router(router)
