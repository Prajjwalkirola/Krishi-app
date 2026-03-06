# KRISHI ML Pipeline Architecture

## Overview
Complete ML pipeline system for KRISHI Smart Agriculture platform with disease detection, soil analysis, weather prediction, and yield forecasting.

## Pipeline Components

### 1. Disease Detection Pipeline
**File**: `pipelines/disease_pipeline.py`
- **Input**: Image bytes (base64 encoded)
- **Model**: MobileNetV2 (224x224, ImageNet weights)
- **Output**: Disease name, confidence, severity, remedies, precautions
- **Process**:
  1. Preprocess image (resize, normalize)
  2. Run CNN prediction
  3. Get AI-generated advice
  4. Return structured response

### 2. Soil Analysis Pipeline
**File**: `pipelines/soil_pipeline.py`
- **Input**: Soil parameters (N, P, K, pH, temperature, humidity, rainfall)
- **Model**: Scikit-learn classifier
- **Output**: Soil health score, fertility class, recommendations
- **Process**:
  1. Preprocess soil data
  2. Scale features
  3. Predict soil health
  4. Generate recommendations

### 3. Weather Prediction Pipeline
**File**: `pipelines/weather_pipeline.py`
- **Input**: Weather parameters (temperature, humidity, rainfall, wind_speed, pressure)
- **Model**: Time-series predictor
- **Output**: Weather forecast with conditions
- **Process**:
  1. Preprocess weather data
  2. Scale features
  3. Predict weather parameters
  4. Classify weather condition

### 4. Yield Prediction Pipeline
**File**: `pipelines/yield_pipeline.py`
- **Input**: Crop type, weather, soil parameters
- **Model**: Deep neural network
- **Output**: Predicted yield, confidence, unit
- **Process**:
  1. Encode crop type
  2. Scale features
  3. Predict yield
  4. Calculate confidence

## Neural Engine

**File**: `core/neural_engine.py`

### Models
1. **Disease Model**: MobileNetV2 + Dense layers (10 classes)
2. **Yield Model**: Deep NN (64→32→1 neurons)
3. **Soil Model**: MLP (32→16→3 neurons)
4. **Smart Query**: LSTM-based NLP (intent classification)

### Methods
- `predict_disease(image)`: Disease detection
- `predict_yield(features)`: Yield forecasting
- `analyze_soil(soil_data)`: Soil health analysis
- `process_smart_query(query)`: Intent classification

## Pipeline Orchestrator

**File**: `pipelines/orchestrator.py`

Central manager for all pipelines:
```python
from pipelines.orchestrator import orchestrator

# Get specific pipeline
disease_pipeline = orchestrator.get_disease_pipeline()
soil_pipeline = orchestrator.get_soil_pipeline()

# Health check
status = orchestrator.health_check()
```

## Schemas

### Disease Schema
```python
class DiseaseResponse(BaseModel):
    disease_detected: bool
    disease_name: Optional[str]
    confidence: float
    severity: Optional[str]
    remedies: List[str]
    precautions: List[str]
```

### Soil Schema
```python
class SoilResponse(BaseModel):
    soil_health_score: float
    fertility_class: str
    recommendations: List[str]
```

### Weather Schema
```python
class WeatherResponse(BaseModel):
    temperature: float
    humidity: float
    rainfall: float
    wind_speed: float
    pressure: float
    weather_condition: str
```

### Yield Schema
```python
class YieldResponse(BaseModel):
    predicted_yield: float
    yield_unit: str
    confidence: float
```

## API Integration

### FastAPI Routes
All pipelines integrated into FastAPI app:
- `/disease/detect` - Disease detection
- `/soil/analyze` - Soil analysis
- `/weather/predict` - Weather forecast
- `/yield/predict` - Yield prediction
- `/smart-query/process` - Smart query processing

### Health Check
```bash
GET http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "neural_engine": {
    "loaded_models": ["disease", "yield", "soil"],
    "model_count": 3
  },
  "pipelines": {
    "disease": true,
    "soil": true,
    "weather": true,
    "yield": true
  }
}
```

## Data Flow

```
User Input → Route Handler → Pipeline → Neural Engine → Response
     ↓            ↓              ↓            ↓            ↓
  Image/Data   Validation   Preprocess   Prediction   Format
```

## File Structure

```
ml_service/
├── pipelines/
│   ├── __init__.py
│   ├── disease_pipeline.py
│   ├── soil_pipeline.py
│   ├── weather_pipeline.py
│   ├── yield_pipeline.py
│   └── orchestrator.py
├── core/
│   ├── neural_engine.py
│   ├── config.py
│   └── logger.py
├── schemas/
│   ├── disease_schema.py
│   ├── soil_schema.py
│   ├── weather_schema.py
│   └── yield_schema.py
├── routes/
│   ├── disease.py
│   ├── soil.py
│   ├── weather.py
│   ├── yield.py
│   └── smart_query.py
├── utils/
│   ├── image_utils.py
│   └── preprocess.py
├── app.py
├── validate_pipeline.py
└── START_ML_SERVICE.bat
```

## Startup Sequence

1. Load environment variables (.env)
2. Initialize logger
3. Load neural engine models
4. Initialize pipeline orchestrator
5. Register FastAPI routes
6. Start uvicorn server (port 8000)

## Validation

Run pipeline validation:
```bash
python validate_pipeline.py
```

Checks:
- Python version (3.8+)
- Required packages
- Directory structure
- Pipeline files
- Schema files
- Core files
- Environment configuration

## Startup

```bash
START_ML_SERVICE.bat
```

Or manually:
```bash
cd d:\project\krishi-backend\ml_service
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## Testing

Test endpoints:
```bash
# Health check
curl http://localhost:8000/health

# Disease detection
curl -X POST http://localhost:8000/disease/detect \
  -H "Content-Type: application/json" \
  -d '{"image_data": "base64_encoded_image"}'

# Soil analysis
curl -X POST http://localhost:8000/soil/analyze \
  -H "Content-Type: application/json" \
  -d '{"N": 40, "P": 30, "K": 20, "pH": 6.5}'
```

## Dependencies

Core packages:
- fastapi
- uvicorn
- tensorflow
- numpy
- pandas
- scikit-learn
- opencv-python
- pillow
- pydantic
- python-dotenv

## Environment Variables

Required in `.env`:
```
DATA_GOV_API_KEY=579b464db66ec23bdd000001e1bbe46af5644da870b46358e7673b02
OPENROUTER_API_KEY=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
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/krishi_db
BACKEND_URL=http://localhost:8081
```

## Troubleshooting

### Import Errors
```bash
pip install -r requirements.txt
```

### Model Loading Errors
- Check models/ directory exists
- Verify model files (.h5, .pkl)
- Check file permissions

### Port Already in Use
```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### TensorFlow Warnings
- Normal for CPU-only systems
- GPU acceleration optional
- Models work on CPU

## Performance

- Disease detection: ~500ms
- Soil analysis: ~100ms
- Weather prediction: ~150ms
- Yield prediction: ~200ms

## Future Enhancements

1. Model versioning
2. A/B testing framework
3. Real-time monitoring
4. Distributed inference
5. Model retraining pipeline
6. Caching layer
7. Load balancing
8. GPU acceleration
