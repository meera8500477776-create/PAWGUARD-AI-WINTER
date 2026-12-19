from contextlib import asynccontextmanager
from backend.ai_app import app
from backend import main,auth,reports,advanced_ai
@asynccontextmanager
async def lifespan(app):
    main.init()
    auth.init_auth()
    reports.init_reports()
    advanced_ai.init_agent()
    yield
app.router.lifespan_context=lifespan
app.include_router(advanced_ai.router)
