package com.krishi.app.service.scheduler;

import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
public class WeatherScheduler {

    @Scheduled(cron = "0 0 */6 * * *") // every 6 hours
    public void refreshWeatherCache() {
        // Placeholder scheduler hook for periodic weather refresh.
        System.out.println("WeatherScheduler: periodic weather refresh triggered");
    }
}
