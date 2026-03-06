package com.krishi.app.controller;

import com.krishi.app.model.*;
import com.krishi.app.service.call.*;
import com.krishi.app.service.twilio.TwilioService;
import com.krishi.app.service.weather.WeatherService;
import com.krishi.app.service.crop.CropService;
import com.krishi.app.service.disease.DiseaseService;
import com.krishi.app.dto.call.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.Optional;

@RestController
@RequestMapping("/api/ivr")
public class EnhancedIVRController {

    @Autowired
    private TwilioService twilioService;
    
    @Autowired
    private CallService callService;
    
    @Autowired
    private SpeechService speechService;
    
    @Autowired
    private AIAdvisorService aiAdvisorService;
    
    @Autowired
    private OutboundCallService outboundCallService;
    
    @Autowired
    private WeatherService weatherService;
    
    @Autowired
    private CropService cropService;
    
    @Autowired
    private DiseaseService diseaseService;

    /**
     * Handle incoming call - Entry point
     */
    @PostMapping("/incoming-call")
    public ResponseEntity<String> handleIncomingCall(
            @RequestParam("CallSid") String callSid,
            @RequestParam("From") String from,
            @RequestParam("To") String to) {
        
        // Create call session
        CallSession session = callService.createCallSession(callSid, from);
        
        // Generate welcome menu
        String twiml = generateWelcomeMenu(session);
        
        return ResponseEntity.ok()
                .header("Content-Type", "application/xml")
                .body(twiml);
    }

    /**
     * Generate welcome menu with language selection
     */
    private String generateWelcomeMenu(CallSession session) {
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
               "<Response>\n" +
               "    <Gather numDigits=\"1\" action=\"/api/ivr/language\" method=\"POST\">\n" +
               "        <Say voice=\"Polly.Aditi\">नमस्ते! कृषि एआई सेवा में आपका स्वागत है।</Say>\n" +
               "        <Say voice=\"alice\">Welcome to Krishi AI Service.</Say>\n" +
               "        <Say voice=\"Polly.Aditi\">हिंदी के लिए 1 दबाएं।</Say>\n" +
               "        <Say voice=\"alice\">Press 1 for Hindi. Press 2 for English.</Say>\n" +
               "    </Gather>\n" +
               "</Response>";
    }

    /**
     * Handle language selection
     */
    @PostMapping("/language")
    public ResponseEntity<String> handleLanguage(
            @RequestParam("CallSid") String callSid,
            @RequestParam("Digits") String digits) {
        
        String language = digits.equals("1") ? "hi" : "en";
        callService.updateCallSession(callSid, null, "language:" + language, null);
        
        String twiml = generateMainMenu(language);
        
        return ResponseEntity.ok()
                .header("Content-Type", "application/xml")
                .body(twiml);
    }

    /**
     * Generate main IVR menu
     */
    private String generateMainMenu(String language) {
        String voice = language.equals("hi") ? "Polly.Aditi" : "alice";
        
        if (language.equals("hi")) {
            return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                   "<Response>\n" +
                   "    <Gather numDigits=\"1\" action=\"/api/ivr/menu\" method=\"POST\">\n" +
                   "        <Say voice=\"" + voice + "\">मौसम की जानकारी के लिए 1 दबाएं।</Say>\n" +
                   "        <Say voice=\"" + voice + "\">फसल सलाह के लिए 2 दबाएं।</Say>\n" +
                   "        <Say voice=\"" + voice + "\">रोग की जानकारी के लिए 3 दबाएं।</Say>\n" +
                   "        <Say voice=\"" + voice + "\">एआई सलाहकार से बात करने के लिए 4 दबाएं।</Say>\n" +
                   "        <Say voice=\"" + voice + "\">मेनू दोहराने के लिए 9 दबाएं।</Say>\n" +
                   "    </Gather>\n" +
                   "</Response>";
        } else {
            return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                   "<Response>\n" +
                   "    <Gather numDigits=\"1\" action=\"/api/ivr/menu\" method=\"POST\">\n" +
                   "        <Say voice=\"" + voice + "\">Press 1 for Weather Information.</Say>\n" +
                   "        <Say voice=\"" + voice + "\">Press 2 for Crop Advice.</Say>\n" +
                   "        <Say voice=\"" + voice + "\">Press 3 for Disease Help.</Say>\n" +
                   "        <Say voice=\"" + voice + "\">Press 4 for AI Voice Advisor.</Say>\n" +
                   "        <Say voice=\"" + voice + "\">Press 9 to repeat menu.</Say>\n" +
                   "    </Gather>\n" +
                   "</Response>";
        }
    }

    /**
     * Handle menu selection
     */
    @PostMapping("/menu")
    public ResponseEntity<String> handleMenu(
            @RequestParam("CallSid") String callSid,
            @RequestParam("Digits") String digits) {
        
        String twiml = "";
        
        switch (digits) {
            case "1":
                callService.updateCallSession(callSid, "WEATHER", null, null);
                twiml = handleWeatherMenu(callSid);
                break;
            case "2":
                callService.updateCallSession(callSid, "CROP_ADVICE", null, null);
                twiml = handleCropAdviceMenu(callSid);
                break;
            case "3":
                callService.updateCallSession(callSid, "DISEASE", null, null);
                twiml = handleDiseaseMenu(callSid);
                break;
            case "4":
                callService.updateCallSession(callSid, "AI_ADVISOR", null, null);
                twiml = handleAIAdvisorMenu(callSid);
                break;
            case "9":
                twiml = generateMainMenu("hi");
                break;
            default:
                twiml = generateMainMenu("hi");
                break;
        }
        
        return ResponseEntity.ok()
                .header("Content-Type", "application/xml")
                .body(twiml);
    }

    /**
     * Weather information menu
     */
    private String handleWeatherMenu(String callSid) {
        Optional<CallSession> sessionOpt = callService.getActiveSession(callSid);
        if (sessionOpt.isEmpty()) return generateMainMenu("hi");
        
        CallSession session = sessionOpt.get();
        String language = session.getLanguage();
        
        return speechService.generateSpeechGatherTwiML(
            language.equals("hi") ? 
                "अपना स्थान बताएं। उदाहरण के लिए, दिल्ली या मुंबई।" :
                "Please tell your location. For example, Delhi or Mumbai.",
            "/api/ivr/weather-response",
            language
        );
    }

    /**
     * Process weather response
     */
    @PostMapping("/weather-response")
    public ResponseEntity<String> handleWeatherResponse(
            @RequestParam("CallSid") String callSid,
            @RequestParam(value = "SpeechResult", required = false) String speechResult) {
        
        if (speechResult == null || speechResult.isEmpty()) {
            return ResponseEntity.ok()
                    .header("Content-Type", "application/xml")
                    .body(generateMainMenu("hi"));
        }
        
        // Get weather info
        String weatherInfo = "Temperature is 28 degrees. Clear sky expected.";
        
        String twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                       "<Response>\n" +
                       "    <Say voice=\"Polly.Aditi\">" + weatherInfo + "</Say>\n" +
                       "    <Pause length=\"1\"/>\n" +
                       "    <Say voice=\"Polly.Aditi\">धन्यवाद। Thank you for calling.</Say>\n" +
                       "</Response>";
        
        callService.endCallSession(callSid);
        
        return ResponseEntity.ok()
                .header("Content-Type", "application/xml")
                .body(twiml);
    }

    /**
     * Crop advice menu
     */
    private String handleCropAdviceMenu(String callSid) {
        return speechService.generateSpeechGatherTwiML(
            "अपनी फसल के बारे में बताएं। उदाहरण के लिए, गेहूं या धान।",
            "/api/ivr/crop-advice-response",
            "hi"
        );
    }

    /**
     * Disease reporting menu
     */
    private String handleDiseaseMenu(String callSid) {
        return speechService.generateSpeechGatherTwiML(
            "अपनी फसल की समस्या बताएं। उदाहरण के लिए, पत्तियां पीली हो रही हैं।",
            "/api/ivr/disease-response",
            "hi"
        );
    }

    /**
     * AI Advisor menu
     */
    private String handleAIAdvisorMenu(String callSid) {
        return speechService.generateSpeechGatherTwiML(
            "अपना सवाल पूछें। मैं आपकी मदद करूंगा।",
            "/api/ivr/ai-response",
            "hi"
        );
    }

    /**
     * Handle AI advisor response
     */
    @PostMapping("/ai-response")
    public ResponseEntity<String> handleAIResponse(
            @RequestParam("CallSid") String callSid,
            @RequestParam(value = "SpeechResult", required = false) String speechResult) {
        
        if (speechResult == null || speechResult.isEmpty()) {
            return ResponseEntity.ok()
                    .header("Content-Type", "application/xml")
                    .body(generateMainMenu("hi"));
        }
        
        Optional<CallSession> sessionOpt = callService.getActiveSession(callSid);
        Long farmerId = sessionOpt.map(s -> s.getFarmer() != null ? s.getFarmer().getId() : null).orElse(null);
        
        // Get AI response
        String aiResponse = aiAdvisorService.processVoiceQuery(speechResult, farmerId, "hi");
        
        String twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                       "<Response>\n" +
                       "    <Say voice=\"Polly.Aditi\">" + aiResponse + "</Say>\n" +
                       "    <Pause length=\"1\"/>\n" +
                       "    <Say voice=\"Polly.Aditi\">धन्यवाद।</Say>\n" +
                       "</Response>";
        
        callService.updateCallSession(callSid, null, speechResult, aiResponse);
        callService.endCallSession(callSid);
        
        return ResponseEntity.ok()
                .header("Content-Type", "application/xml")
                .body(twiml);
    }

    /**
     * Handle alert message playback
     */
    @GetMapping("/alert-message")
    public ResponseEntity<String> handleAlertMessage(@RequestParam("alertId") Long alertId) {
        // Get alert and generate TwiML
        String twiml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                       "<Response>\n" +
                       "    <Say voice=\"Polly.Aditi\">यह एक महत्वपूर्ण सूचना है।</Say>\n" +
                       "</Response>";
        
        return ResponseEntity.ok()
                .header("Content-Type", "application/xml")
                .body(twiml);
    }

    /**
     * Handle call status callback
     */
    @PostMapping("/status-callback")
    public ResponseEntity<String> handleStatusCallback(
            @RequestParam("CallSid") String callSid,
            @RequestParam("CallStatus") String callStatus) {
        
        if (callStatus.equals("completed")) {
            callService.endCallSession(callSid);
        }
        
        return ResponseEntity.ok("OK");
    }
}
