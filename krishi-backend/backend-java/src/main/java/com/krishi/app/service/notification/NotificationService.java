package com.krishi.app.service.notification;

import java.util.Map;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;



@Service
public class NotificationService {



    // Firebase integration would be added here for push notifications
    // For now, we'll focus on SMS and voice notifications

    public void sendSMS(String phoneNumber, String message) {
        System.out.println("SMS: " + phoneNumber + " - " + message);
    }

    public void sendVoiceCall(String phoneNumber, String twimlUrl) {
        System.out.println("Call: " + phoneNumber + " - " + twimlUrl);
    }

    public void sendWeatherAlert(String phoneNumber, Map<String, Object> weatherData) {
        String location = (String) weatherData.get("location");
        String temperature = String.valueOf(weatherData.get("temperature"));
        String humidity = String.valueOf(weatherData.get("humidity"));
        String description = (String) weatherData.get("description");

        String message = String.format(
                "Weather Alert for %s: Temp %s°C, Humidity %s%%, Condition: %s. - Krishi Smart Agriculture",
                location, temperature, humidity, description);

        sendSMS(phoneNumber, message);
    }

    public void sendCropAlert(String phoneNumber, String cropName, String alertType, String message) {
        String alertMessage = String.format(
                "Crop Alert for %s (%s): %s - Krishi Smart Agriculture",
                cropName, alertType, message);

        sendSMS(phoneNumber, alertMessage);
    }

    public void sendTaskReminder(String phoneNumber, String taskName, String dueDate) {
        String message = String.format(
                "Task Reminder: %s is due on %s. Please complete it on time. - Krishi Smart Agriculture",
                taskName, dueDate);

        sendSMS(phoneNumber, message);
    }

    public void sendYieldPredictionAlert(String phoneNumber, String cropName, String predictedYield) {
        String message = String.format(
                "Yield Prediction for %s: Expected yield is %s. Plan your harvest accordingly. - Krishi Smart Agriculture",
                cropName, predictedYield);

        sendSMS(phoneNumber, message);
    }

    public void sendDiseaseAlert(String phoneNumber, String cropName, String disease, String recommendation) {
        String message = String.format(
                "Disease Alert for %s: Detected %s. Recommendation: %s - Krishi Smart Agriculture",
                cropName, disease, recommendation);

        sendSMS(phoneNumber, message);
    }

    // Push notification methods (Firebase integration would be implemented here)
    public void sendPushNotification(String deviceToken, String title, String body, Map<String, String> data) {
        // TODO: Implement Firebase push notification
        System.out.println("Push notification would be sent to device: " + deviceToken);
        System.out.println("Title: " + title);
        System.out.println("Body: " + body);
    }

    public void sendWeatherPushAlert(String deviceToken, Map<String, Object> weatherData) {
        String title = "Weather Update";
        String body = String.format("Current weather in %s: %s°C, %s",
                weatherData.get("location"),
                weatherData.get("temperature"),
                weatherData.get("description"));

        sendPushNotification(deviceToken, title, body, Map.of("type", "weather"));
    }

    public void sendCropPushAlert(String deviceToken, String cropName, String alertType) {
        String title = "Crop Alert";
        String body = String.format("%s alert for your %s crop", alertType, cropName);

        sendPushNotification(deviceToken, title, body, Map.of("type", "crop", "crop", cropName));
    }
}
