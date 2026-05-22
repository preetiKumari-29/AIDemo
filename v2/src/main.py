"""
FastAPI application entry point — Customer Details API v2.

Run with:
    uvicorn v2.src.main:app --reload
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import get_settings
from .database import Base, engine
from .routers import customers

settings = get_settings()

# ---------------------------------------------------------------------------
# Create all tables on startup (idempotent — safe to call every time)
# ---------------------------------------------------------------------------
Base.metadata.create_all(bind=engine)

# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(customers.router, prefix=settings.API_PREFIX)

# ---------------------------------------------------------------------------
# Core endpoints
# ---------------------------------------------------------------------------
@app.get("/", status_code=status.HTTP_200_OK, tags=["root"])
def root():
    """API welcome page with endpoint reference."""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "documentation": "/docs",
        "alternative_docs": "/redoc",
        "endpoints": {
            "create_customer":  f"POST   {settings.API_PREFIX}/customers/",
            "list_customers":   f"GET    {settings.API_PREFIX}/customers/",
            "get_customer":     f"GET    {settings.API_PREFIX}/customers/{{id}}",
            "update_customer":  f"PUT    {settings.API_PREFIX}/customers/{{id}}",
            "delete_customer":  f"DELETE {settings.API_PREFIX}/customers/{{id}}",
            "customer_count":   f"GET    {settings.API_PREFIX}/customers/stats/count",
        },
    }


@app.get("/health", status_code=status.HTTP_200_OK, tags=["root"])
def health_check():
    """Liveness probe — returns 200 when the service is up."""
    return {"status": "healthy", "version": settings.APP_VERSION}


# ---------------------------------------------------------------------------
# Global error handler
# ---------------------------------------------------------------------------
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )
