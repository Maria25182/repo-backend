from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from .core.database import Base, engine
from .routers import auth, users

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Auth API", 
    version="1.0.0", 
    description="API REST con FastAPI para autenticación y gestión de usuarios",
    docs_url=None,  # Disable default Swagger UI
    redoc_url=None  # Disable default ReDoc
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)

@app.get("/health")
def health_check():
    """
    Health check endpoint to verify API is running.
    
    Returns:
        dict: Status of the API
    """
    return {"status": "ok"}

@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    """
    Custom Swagger UI with enhanced documentation
    """
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="Auth API Docs",
        swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png"
    )

@app.get("/redoc", include_in_schema=False)
async def redoc_html():
    """
    ReDoc documentation page
    """
    return get_redoc_html(
        openapi_url="/openapi.json",
        title="Auth API Docs"
    )