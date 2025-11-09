from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.config.database import db_config
from app.routers import tasks
from app.utils.logger import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events
    """
    # Startup
    logger.info("Starting FastAPI application...")
    db_config.initialize_pools()
    logger.info("Application started successfully!\n")
    
    yield
    
    # Shutdown
    logger.info("\nShutting down application...")
    db_config.close_pools()
    logger.info("Application shutdown complete")

app = FastAPI(
    title="Task API",
    description="Secure Task Management API with SSL/TLS and separated database users",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(tasks.router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Task API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    - Verifies database connectivity
    - Shows SSL status
    """
    try:
        conn = db_config.read_pool.getconn()
        cursor = conn.cursor()
        
        # Check SSL status
        cursor.execute("""
            SELECT ssl, version 
            FROM pg_stat_ssl 
            WHERE pid = pg_backend_pid()
        """)
        ssl_info = cursor.fetchone()
        
        cursor.close()
        db_config.read_pool.putconn(conn)
        
        return {
            "status": "healthy",
            "database": "connected",
            "ssl_enabled": ssl_info[0] if ssl_info else False,
            "ssl_version": ssl_info[1] if ssl_info and ssl_info[0] else None
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }