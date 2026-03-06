package com.krishi.app.scheduler;

import com.krishi.app.service.cache.RedisCacheService;
import com.krishi.app.service.weather.WeatherService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.Arrays;
import java.util.List;

@Component
public class WeatherUpdateScheduler {

    @Autowired
    private WeatherService weatherService;

    @Autowired
    private RedisCacheService cacheService;

    // List of major agricultural locations in India for weather updates
    private static final List<String> AGRICULTURAL_LOCATIONS = Arrays.asList(
            "Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata", "Hyderabad",
            "Pune", "Ahmedabad", "Jaipur", "Lucknow", "Kanpur", "Nagpur",
            "Indore", "Bhopal", "Patna", "Ranchi", "Guwahati", "Bhubaneswar");

    // Update weather data every 30 minutes
    @Scheduled(fixedRate = 1800000) // 30 minutes in milliseconds
    public void updateWeatherData() {
        System.out.println("Starting scheduled weather data update...");

        for (String location : AGRICULTURAL_LOCATIONS) {
            try {
                // Get fresh weather data from API
                ResponseEntity<?> response = weatherService.predictWeather(java.util.Map.of("location", location));
                if (response.getStatusCode().is2xxSuccessful()) {
                    Object weatherData = response.getBody();

                    // Cache the weather data
                    cacheService.cacheWeatherData(location, weatherData);

                    System.out.println("Updated weather data for: " + location);
                } else {
                    System.err.println("Failed to update weather data for: " + location);
                }

                // Add small delay to avoid API rate limits
                Thread.sleep(1000);

            } catch (Exception e) {
                System.err.println("Error updating weather data for " + location + ": " + e.getMessage());
            }
        }

        System.out.println("Weather data update completed.");
    }

    // Clean up old cache entries daily at 2 AM
    @Scheduled(cron = "0 0 2 * * *")
    public void cleanupCache() {
        System.out.println("Starting cache cleanup...");

        try {
            // Clear expired entries (Redis handles TTL automatically, but we can force
            // cleanup)
            cacheService.clearAllWeatherCache();
            System.out.println("Cache cleanup completed.");
        } catch (Exception e) {
            System.err.println("Error during cache cleanup: " + e.getMessage());
        }
    }
}
