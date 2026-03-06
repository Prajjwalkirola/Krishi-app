# KRISHI ML Models Setup

## Recommended Free Model Stack

| Feature | Model | Status |
|---------|-------|--------|
| Disease Detection | MobileNetV2 + PlantVillage | ✅ |
| Soil Prediction | XGBoost | ✅ |
| Yield Prediction | XGBoost | ✅ |
| Weather Trend | Prophet | ✅ |
| AI Assistant | Ollama (LLaMA/Mistral) or OpenRouter | ✅ |

---

## 1. Disease Detection (MobileNetV2)

**Train:**
```bash
cd krishi-backend/ml_service/training
# Option A: Download PlantVillage from Kaggle, place in data/PlantVillage/
# Option B: Run with synthetic data (demo)
python train_disease_mobilenet.py
```

**PlantVillage dataset:** https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset  
Place extracted folders under `training/data/PlantVillage/` with class subfolders.

### Advanced CV Stack (Crop Tracking + Disease + Hard-Example Replay)

Use this for stronger real-world camera robustness (crop vs non-crop filtering + disease classification):

```bash
cd krishi-backend/ml_service/training
python train_crop_vision_stack.py --dataset-root ./data/cv_dataset --epochs 12 --batch-size 32
```

Expected dataset layout:
```
data/cv_dataset/
  crop_vs_noncrop/
    crop/
    non_crop/
  disease/
    Healthy/
    <DiseaseClass1>/
    <DiseaseClass2>/
```

Outputs:
- `models/crop_detector.h5`
- `models/disease_model.h5`
- `models/disease_classes.npy`
- `models/vision_training_metrics.json`

The script includes a reinforcement-style hard-example replay stage (misclassified validation samples are replayed for focused fine-tuning).

---

## 2. Soil & Yield (XGBoost)

**Train:**
```bash
cd krishi-backend/ml_service/training
pip install xgboost
python train_soil.py
python train_yield.py
```

Uses `Crop_recommendation.csv` if present; otherwise synthetic data.

---

## 3. Weather (Prophet)

**Install:**
```bash
pip install prophet
```

Prophet enhances Open-Meteo API data for rainfall/temperature trend forecasting.  
No extra training needed – runs on live API data.

---

## 4. AI Assistant (Ollama / OpenRouter)

**Local (Ollama):**
```bash
# Install Ollama from https://ollama.ai
ollama pull llama3
ollama pull mistral   # optional
```

Set in `.env`:
```
USE_OLLAMA=true
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3
```

**Cloud (OpenRouter):**
```
USE_OLLAMA=false
OPENROUTER_API_KEY=sk-or-v1-xxxx
```
