package com.krishi.app.service.notification;

import java.util.Map;

import org.springframework.stereotype.Service;

@Service
public class AlertService {

    private final NotificationService notificationService;

    public AlertService(NotificationService notificationService) {
        this.notificationService = notificationService;
    }

    public void sendGenericAlert(String phoneNumber, String title, String message) {
        notificationService.sendSMS(phoneNumber, title + ": " + message);
    }

    public void sendWeatherAlert(String phoneNumber, Map<String, Object> weatherData) {
        notificationService.sendWeatherAlert(phoneNumber, weatherData);
    }
}
