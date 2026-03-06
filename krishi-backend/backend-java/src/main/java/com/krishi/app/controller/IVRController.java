package com.krishi.app.controller;


import com.krishi.app.service.weather.WeatherService;
import com.krishi.app.service.crop.CropService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/ivr")

public class IVRController {



    @Autowired
    private WeatherService weatherService;

    @Autowired
    private CropService cropService;

    @GetMapping("/menu")
    public ResponseEntity<String> getIVRMenu() {
        String twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><Response><Say>Menu</Say></Response>";
        return ResponseEntity.ok()
                .header("Content-Type", "application/xml")
                .body(twiml);
    }

    @PostMapping("/menu")
    public ResponseEntity<String> handleIVRMenu(@RequestParam("Digits") String digits) {
        String twiml = "";

        switch (digits) {
            case "1":
                // Weather information
                twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                        "<Response>\n" +
                        "    <Gather numDigits=\"10\" action=\"/ivr/weather\" method=\"POST\">\n" +
                        "        <Say voice=\"alice\">Please enter your location code.</Say>\n" +
                        "    </Gather>\n" +
                        "</Response>";
                break;
            case "2":
                // Crop advice
                twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                        "<Response>\n" +
                        "    <Gather numDigits=\"1\" action=\"/ivr/crop-advice\" method=\"POST\">\n" +
                        "        <Say voice=\"alice\">Press 1 for rice, 2 for wheat, 3 for maize.</Say>\n" +
                        "    </Gather>\n" +
                        "</Response>";
                break;
            case "3":
                // Speak with advisor
                twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                        "<Response>\n" +
                        "    <Say voice=\"alice\">Connecting you to an agricultural advisor. Please hold.</Say>\n" +
                        "    <Dial>+1234567890</Dial>\n" + // Replace with actual advisor number
                        "</Response>";
                break;
            default:
                twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><Response><Say>Menu</Say></Response>";
                break;
        }

        return ResponseEntity.ok()
                .header("Content-Type", "application/xml")
                .body(twiml);
    }

    @PostMapping("/weather")
    public ResponseEntity<String> getWeatherIVR(@RequestParam("Digits") String location) {
        try {
            // For demo, use a default location. In real implementation, map digits to
            // location
            String defaultLocation = "Delhi"; // Map digits to actual location

            ResponseEntity<?> weatherResponse = weatherService
                    .predictWeather(java.util.Map.of("location", defaultLocation));
            if (weatherResponse.getStatusCode().is2xxSuccessful()) {
                java.util.Map<String, Object> data = (java.util.Map<String, Object>) weatherResponse.getBody();
                String temperature = String.valueOf(data.get("temperature"));
                String humidity = String.valueOf(data.get("humidity"));
                String description = (String) data.get("description");

                String twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><Response><Say>Weather: " + temperature + " degrees</Say></Response>";
                return ResponseEntity.ok()
                        .header("Content-Type", "application/xml")
                        .body(twiml);
            } else {
                String twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                        "<Response>\n" +
                        "    <Say voice=\"alice\">Sorry, weather information is not available right now.</Say>\n" +
                        "</Response>";
                return ResponseEntity.ok()
                        .header("Content-Type", "application/xml")
                        .body(twiml);
            }
        } catch (Exception e) {
            String twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                    "<Response>\n" +
                    "    <Say voice=\"alice\">Sorry, there was an error retrieving weather information.</Say>\n" +
                    "</Response>";
            return ResponseEntity.ok()
                    .header("Content-Type", "application/xml")
                    .body(twiml);
        }
    }

    @PostMapping("/crop-advice")
    public ResponseEntity<String> getCropAdviceIVR(@RequestParam("Digits") String cropChoice) {
        String cropName = "";
        String advice = "";

        switch (cropChoice) {
            case "1":
                cropName = "Rice";
                advice = "For rice, ensure proper water management and watch for pest infestations.";
                break;
            case "2":
                cropName = "Wheat";
                advice = "For wheat, monitor soil moisture and apply fertilizers at the right time.";
                break;
            case "3":
                cropName = "Maize";
                advice = "For maize, ensure proper spacing and watch for corn borer attacks.";
                break;
            default:
                advice = "Invalid choice. Please try again.";
                break;
        }

        String twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><Response><Say>" + advice + "</Say></Response>";
        return ResponseEntity.ok()
                .header("Content-Type", "application/xml")
                .body(twiml);
    }
}
