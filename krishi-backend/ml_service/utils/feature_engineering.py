def fertility_score(n, p, k, ph):
    score = (n + p + k) / 3
    if 6.0 <= ph <= 7.5:
        score += 10
    return round(score, 2)

def create_weather_features(lat, lon):
    # Simple features for weather prediction
    return [lat, lon, lat * lon, lat + lon]

def create_soil_features(lat, lon):
    # Simple features for soil analysis
    return [lat, lon, lat * lon, lat + lon]

def create_yield_features(lat, lon, crop_type, area):
    # Simple features for yield prediction
    crop_encoded = hash(crop_type) % 100  # Simple encoding
    return [lat, lon, crop_encoded, area, lat * lon, lat + area]