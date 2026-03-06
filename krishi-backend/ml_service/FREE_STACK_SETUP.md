# KRISHI Free Stack Setup

## Services Used (All FREE)

| Service | API | API Key | Notes |
|---------|-----|---------|-------|
| **Weather** | Open-Meteo | ❌ None | 10,000 calls/day |
| **Location** | Nominatim | ❌ None | Geocoding & reverse geocode |
| **Soil** | SoilGrids | ❌ None | 5 calls/min fair use |
| **AI Assistant** | OpenRouter | ✅ Required | Free tier at openrouter.ai |
| **Market Prices** | data.gov.in | ✅ Required | Free at data.gov.in |
| **Disease** | Local ML | ❌ None | TensorFlow model |

---

## API Keys (Optional - for full features)

### 1. OpenRouter (AI Assistant)
- Sign up: https://openrouter.ai
- Free tier: DeepSeek, Venice models
- Add to `.env`:
```
OPENROUTER_API_KEY=sk-or-v1-xxxxx
```

### 2. data.gov.in (Agmarknet Market Prices)
- Sign up: https://data.gov.in
- Get API key from your profile
- Add to `.env`:
```
DATA_GOV_IN_API_KEY=your-api-key
```
- Update `services/agmarknet_service.py` with correct resource ID from data.gov.in catalog

---

## Run ML Service

```bash
cd krishi-backend/ml_service
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

---

## Endpoints

- `GET /weather/predict?location=Delhi` or `?latitude=28.6&longitude=77.2`
- `GET /geocode/search?q=Delhi`
- `GET /geocode/reverse?lat=28.6&lon=77.2`
- `GET /soil/location?lat=28.6&lon=77.2` (SoilGrids)
- `POST /soil/home-test` (DIY soil analysis)
- `POST /ai/chat` (OpenRouter AI)
- `GET /market/prices?commodity=Wheat`
