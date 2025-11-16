"""
LinkedIn Outreach Automation - FastAPI Application

Main application file with all API endpoints
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from loguru import logger
import sys

from app.database import engine, get_db, Base
from app.routers import auth, connections, messages, prospects
from app.schemas import HealthCheck
from app.models import LinkedInSession

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO"
)
logger.add(
    "logs/app.log",
    rotation="500 MB",
    retention="10 days",
    level="DEBUG"
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="LinkedIn Outreach Automation API",
    description="Automated LinkedIn outreach using n8n + Python microservice",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(connections.router)
app.include_router(messages.router)
app.include_router(prospects.router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "name": "LinkedIn Outreach Automation API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthCheck, tags=["Health"])
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint for monitoring
    """
    try:
        # Check database connection
        db.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        db_status = "unhealthy"

    # Check LinkedIn session
    try:
        active_session = db.query(LinkedInSession).filter(
            LinkedInSession.is_active == True
        ).first()
        linkedin_status = "active" if active_session else "inactive"
    except:
        linkedin_status = "unknown"

    return HealthCheck(
        status="healthy" if db_status == "healthy" else "degraded",
        database=db_status,
        linkedin_session=linkedin_status,
        version="1.0.0"
    )


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("🚀 LinkedIn Outreach Automation API starting up...")
    logger.info("📚 API Documentation available at /docs")
    logger.info("✅ Application ready!")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("👋 Shutting down LinkedIn Outreach Automation API...")

    # Close LinkedIn browser if running
    from app.automation.linkedin import linkedin_bot
    if linkedin_bot and linkedin_bot.browser:
        await linkedin_bot.close_browser()
        logger.info("🔒 LinkedIn browser session closed")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
