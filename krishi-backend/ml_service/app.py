from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.weather import router as weather_router
from routes.soil import router as soil_router
from routes.crop_yield import router as yield_router
from routes.disease import router as disease_router
from routes.ai import router as ai_router
from routes.market import router as market_router
from routes.geocode import router as geocode_router
from routes.voice import (
    router as voice_router,
    FarmerQueryRequest,
    execute_farmer_query,
)
from routes.smart_query import router as smart_query_router
from routes.pipeline import router as pipeline_router
from routes.task_plan import router as task_plan_router
from routes.nlp import router as nlp_router
from routes.vision import router as vision_router
from core.logger import setup_logger
from core.config import Config
from core.neural_engine import neural_engine
from pipelines.orchestrator import orchestrator

# Setup logger
logger = setup_logger()

# Print configuration
Config.print_config()

# Initialize neural engine and pipelines
logger.info("Initializing Neural Engine...")
logger.info(f"Neural Engine Models: {list(neural_engine.models.keys())}")
logger.info(f"Pipeline Status: {orchestrator.health_check()}")

app = FastAPI(
    title="KRISHI ML Service",
    version="1.0.0",
    description="Machine Learning service for KRISHI Smart Agriculture platform"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(weather_router, prefix="/weather", tags=["Weather"])
app.include_router(soil_router, prefix="/soil", tags=["Soil"])
app.include_router(yield_router, prefix="/yield", tags=["Yield"])
app.include_router(disease_router, prefix="/disease", tags=["Disease"])
app.include_router(ai_router, prefix="/ai", tags=["AI Assistant"])
app.include_router(market_router, prefix="/market", tags=["Market"])
app.include_router(geocode_router, prefix="/geocode", tags=["Location"])
app.include_router(voice_router, prefix="/voice", tags=["Voice"])
app.include_router(smart_query_router, prefix="/smart-query", tags=["Smart Query"])
app.include_router(pipeline_router, prefix="/pipeline", tags=["Pipeline Workflow"])
app.include_router(task_plan_router, prefix="/tasks", tags=["Task Planning"])
app.include_router(nlp_router, prefix="/nlp", tags=["NLP"])
app.include_router(vision_router, prefix="/vision", tags=["Computer Vision"])


@app.post("/farmer-query", tags=["Voice"])
async def farmer_query_alias(request: FarmerQueryRequest):
    """
    Root alias for GSM gateway compatibility.
    """
    return await execute_farmer_query(request)

@app.get("/")
async def root():
    return {
        "message": "KRISHI ML Service is running",
        "version": "1.0.0",
        "status": "healthy",
        "endpoints": [
            "/weather", "/soil", "/yield", "/disease", 
            "/ai", "/market", "/geocode", "/voice", "/smart-query", "/pipeline", "/tasks",
            "/vision",
            "/nlp"
        ]
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "ML Service",
        "version": "1.0.0",
        "config": {
            "data_gov_api": bool(Config.DATA_GOV_API_KEY),
            "openrouter_api": bool(Config.OPENROUTER_API_KEY),
            "backend_connected": True
        },
        "neural_engine": {
            "loaded_models": list(neural_engine.models.keys()),
            "model_count": len(neural_engine.models)
        },
        "pipelines": orchestrator.health_check()
    }
