#!/bin/bash
set -e

# Check if required models exist
echo "Checking for required ML models..."
if [ ! -f "models/weather_model.pkl" ]; then
    echo "ERROR: Weather model missing at models/weather_model.pkl"
    exit 1
fi

if [ ! -f "models/soil_model.pkl" ]; then
    echo "ERROR: Soil model missing at models/soil_model.pkl"
    exit 1
fi

if [ ! -f "models/yield_model.pkl" ]; then
    echo "ERROR: Yield model missing at models/yield_model.pkl"
    exit 1
fi

if [ ! -f "models/disease_model.h5" ]; then
    echo "ERROR: Disease model missing at models/disease_model.h5"
    exit 1
fi

echo "All models found. Starting application..."

# Execute the main command
exec "$@"