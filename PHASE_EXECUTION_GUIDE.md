# Krishi Smart Assistant - Phase Execution Guide

This guide maps implementation to five delivery phases and includes verification commands.

## Phase 1 - Mobile Foundation
- Added first-launch setup flow with:
  - language selection
  - location/camera/microphone/storage permission rationale
- Added centralized route generator for major modules:
  - dashboard, crops, tasks, weather, soil, yield, market, disease, profile, voice info
- Added offline-friendly API fallback cache in Flutter `ApiClient` for GET/ML GET calls.

## Phase 2 - Core Backend Stabilization
- Chat service no longer uses hardcoded user IDs.
- Chat now resolves authenticated user from JWT session cookie.
- Chat endpoint now calls ML AI endpoint (`/ai/chat`) through configured `ml-service.url`.
- Dashboard endpoint now returns aggregated live data from repositories instead of static mock values.
- Added mobile OTP auth flow endpoints:
  - `POST /auth/otp/request`
  - `POST /auth/otp/verify`
- Added AI insights endpoint consumed by Flutter dashboard:
  - `POST /api/ai/insights/{pageContext}`

## Phase 3 - ML Pipeline Reliability
- Model loading now supports real artifact discovery and serializer compatibility.
- Added integrated pipeline model observability endpoint:
  - `GET /pipeline/health/models`
- Pipelines report model/scaler status and loaded path metadata.

## Phase 4 - Voice/AI Integration Hardening
- Voice ML integration service now uses encoded URI parameters and safer response parsing.
- Keeps translation and voice-query paths stable for low-bandwidth IVR calls.

## Phase 5 - Production Readiness Checks
- Java compile check: `backend-java/mvnw.cmd -DskipTests compile`
- Flutter analysis check: `flutter analyze`
- ML app import/model check:
  - `python -c "import app; from pipelines.orchestrator import orchestrator; print(orchestrator.model_status())"`

## Runtime Endpoints to Validate
- Backend:
  - `GET /api/dashboard`
  - `POST /auth/otp/request`
  - `POST /auth/otp/verify`
  - `POST /api/ai/insights/dashboard`
  - `POST /api/chat/message`
  - `GET /api/chat/history`
- ML Service:
  - `POST /pipeline/run`
  - `GET /pipeline/health/models`
  - `POST /weather/analyze`
  - `POST /soil/analyze`
  - `POST /crop_yield/predict`
  - `POST /disease/detect`

## Notes
- Flutter still has non-blocking lints (mostly deprecations/style).
- Prioritize replacing deprecated Geolocator options and legacy `withOpacity` calls in UI files during cleanup sprint.
