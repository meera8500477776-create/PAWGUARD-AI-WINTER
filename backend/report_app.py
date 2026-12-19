"""Current authenticated app with private animal reports."""
from contextlib import asynccontextmanager
from backend import secure,main,auth,reports

app=secure.app
@asynccontextmanager
async def lifespan(app):
    main.init()
    auth.init_auth()
    reports.init_reports()
    yield
app.router.lifespan_context=lifespan
app.include_router(reports.router)
