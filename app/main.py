from fastapi import FastAPI
from app.api.routes.validate import router as validate_router
from app.api.routes.health import router as health_router
from app.api.routes.match import router as match_router
from app.api.routes.process import router as process_router

# 🔹 FastAPI app instance
app = FastAPI(
    title="Document Intelligence Service",
    version="1.0.0"
)

# 🔹 Register routes
app.include_router(validate_router)
app.include_router(health_router)
app.include_router(match_router)
app.include_router(process_router)
