from contextlib import asynccontextmanager
from backend.advanced_app import app
from backend import main,auth,reports,advanced_ai,missions
@asynccontextmanager
async def lifespan(app):
    main.init()
    auth.init_auth()
    reports.init_reports()
    advanced_ai.init_agent()
    missions.init_missions()
    yield
app.router.lifespan_context=lifespan
app.include_router(missions.router)
