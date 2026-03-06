package com.krishi.app.service.cache;

import org.springframework.stereotype.Service;

import java.time.Duration;
import java.util.concurrent.ConcurrentHashMap;
import java.util.Map;

@Service
public class RedisCacheService {

    // In-memory cache as fallback when Redis is not available
    private final Map<String, CacheEntry> cache = new ConcurrentHashMap<>();

    private static final Duration WEATHER_CACHE_DURATION = Duration.ofMinutes(30);
    private static final Duration PREDICTION_CACHE_DURATION = Duration.ofHours(1);

    // Inner class for cache entries with expiry
    private static class CacheEntry {
        final Object value;
        final long expiryTime;

        CacheEntry(Object value, long expiryTime) {
            this.value = value;
            this.expiryTime = expiryTime;
        }

        boolean isExpired() {
            return System.currentTimeMillis() > expiryTime;
        }
    }

    public void cacheWeatherData(String location, Object weatherData) {
        String key = "weather:" + location.toLowerCase();
        long expiryTime = System.currentTimeMillis() + WEATHER_CACHE_DURATION.toMillis();
        cache.put(key, new CacheEntry(weatherData, expiryTime));
    }

    public Object getCachedWeatherData(String location) {
        String key = "weather:" + location.toLowerCase();
        CacheEntry entry = cache.get(key);
        if (entry != null && !entry.isExpired()) {
            return entry.value;
        } else if (entry != null && entry.isExpired()) {
            cache.remove(key); // Clean up expired entry
        }
        return null;
    }

    public void cachePredictionData(String predictionType, String key, Object data) {
        String cacheKey = predictionType + ":" + key;
        long expiryTime = System.currentTimeMillis() + PREDICTION_CACHE_DURATION.toMillis();
        cache.put(cacheKey, new CacheEntry(data, expiryTime));
    }

    public Object getCachedPredictionData(String predictionType, String key) {
        String cacheKey = predictionType + ":" + key;
        CacheEntry entry = cache.get(cacheKey);
        if (entry != null && !entry.isExpired()) {
            return entry.value;
        } else if (entry != null && entry.isExpired()) {
            cache.remove(cacheKey); // Clean up expired entry
        }
        return null;
    }

    public void invalidateWeatherCache(String location) {
        String key = "weather:" + location.toLowerCase();
        cache.remove(key);
    }

    public void invalidatePredictionCache(String predictionType, String key) {
        String cacheKey = predictionType + ":" + key;
        cache.remove(cacheKey);
    }

    public void clearAllWeatherCache() {
        cache.entrySet().removeIf(entry -> entry.getKey().startsWith("weather:"));
    }

    public void clearAllPredictionCache() {
        cache.entrySet().removeIf(entry -> entry.getKey().contains(":"));
    }

    public boolean isCacheAvailable() {
        // In-memory cache is always available
        return true;
    }
}
