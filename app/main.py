"""
FastAPI main application for QBI Analytics & Risk Scoring
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from schemas import HealthResponse
from utils import model_manager, data_manager
from config_manager import config_manager
import predict
import pricing
import portfolio
import explain
import config
import flags_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("Starting QBI Analytics API...")

    # Load configuration
    config_loaded = config_manager.load_config()
    if not config_loaded:
        logger.warning("Config not loaded - using defaults")

    # Load business risk flags configuration
    flags_config_loaded = config_manager.load_flags_config()
    if not flags_config_loaded:
        logger.warning("Flags config not loaded - using defaults")

    # Load model
    model_loaded = model_manager.load_model()
    if not model_loaded:
        logger.warning("Model not loaded - predictions may fail")

    # Load data
    data_loaded = data_manager.load_data()
    if not data_loaded:
        logger.warning("Data not loaded - some endpoints may fail")

    logger.info("QBI Analytics API started successfully")

    yield

    # Shutdown
    logger.info("Shutting down QBI Analytics API...")


# Create FastAPI app
app = FastAPI(
    title="QBI Analytics & Risk Scoring API",
    description="Backend API for commercial insurance risk scoring and portfolio analytics",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development - restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        model_loaded=model_manager.is_loaded(),
        data_loaded=data_manager.is_loaded(),
        config_loaded=config_manager.is_loaded(),
        flags_config_loaded=config_manager.is_flags_loaded()
    )


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "QBI Analytics & Risk Scoring API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


# Include routers from other modules
app.include_router(predict.router, prefix="/api", tags=["Predictions"])
app.include_router(pricing.router, prefix="/api", tags=["Pricing"])
app.include_router(portfolio.router, prefix="/api", tags=["Portfolio"])
app.include_router(explain.router, prefix="/api", tags=["Explanations"])
app.include_router(config.router, tags=["Configuration"])
app.include_router(flags_config.router, tags=["Business Risk Flags Configuration"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002, reload=True)
