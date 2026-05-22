"""
FastAPI application for Customer Details Management.
"""
from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .routers import customers

# Create FastAPI application
app = FastAPI(
    title="Customer Details API",
    description="A comprehensive CRUD API for managing customer details",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(customers.router)


@app.get("/", status_code=status.HTTP_200_OK)
def root():
    """
    Root endpoint for the Customer Details API.

    **Returns:**
    - API information and available endpoints
    """
    return {
        "message": "Welcome to Customer Details API",
        "version": "1.0.0",
        "documentation": "/docs",
        "alternative_docs": "/redoc",
        "endpoints": {
            "customers": {
                "create": "POST /api/customers/",
                "list": "GET /api/customers/",
                "get": "GET /api/customers/{customer_id}",
                "update": "PUT /api/customers/{customer_id}",
                "delete": "DELETE /api/customers/{customer_id}",
                "search": "GET /api/customers/?search=<term>",
                "by_city": "GET /api/customers/?city=<city>",
                "by_state": "GET /api/customers/?state=<state>",
                "stats": "GET /api/customers/stats/count",
            }
        },
    }


@app.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    """
    Health check endpoint.

    **Returns:**
    - API health status
    """
    return {"status": "healthy"}


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
