from contextlib import asynccontextmanager
from backend.community_app import app
from backend import main,auth,reports,advanced_ai,missions,community,adoption
@asynccontextmanager
async def lifespan(app):
    main.init()
    auth.init_auth()
    reports.init_reports()
    advanced_ai.init_agent()
    missions.init_missions()
    community.init_community()
    adoption.init_pets()
    yield
app.router.lifespan_context=lifespan
app.include_router(adoption.router)
