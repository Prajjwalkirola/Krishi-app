package com.krishi.app.service.call;

import com.krishi.app.model.*;
import com.krishi.app.repository.*;
import com.krishi.app.service.twilio.TwilioService;
import com.krishi.app.dto.call.AlertCallRequestDTO;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.time.LocalDateTime;
import java.util.List;

@Service
public class OutboundCallService {
    
    @Autowired
    private CallAlertRepository callAlertRepository;
    
    @Autowired
    private FarmerRepository farmerRepository;
    
    @Autowired
    private TwilioService twilioService;
    
    @Value("${app.base-url:http://localhost:8081}")
    private String baseUrl;
    
    /**
     * Schedule an alert call to a farmer
     */
    @Transactional
    public CallAlert scheduleAlertCall(AlertCallRequestDTO request) {
        Farmer farmer = farmerRepository.findById(request.getFarmerId())
            .orElseThrow(() -> new RuntimeException("Farmer not found"));
        
        CallAlert alert = new CallAlert();
        alert.setFarmer(farmer);
        alert.setAlertType(request.getAlertType());
        alert.setPriority(request.getPriority());
        alert.setMessage(request.getMessage());
        alert.setScheduledTime(request.getScheduledTime() != null ? 
            request.getScheduledTime() : LocalDateTime.now());
        
        return callAlertRepository.save(alert);
    }
    
    /**
     * Send immediate alert call
     */
    @Transactional
    public CallAlert sendAlertCall(Long farmerId, String alertType, String message) {
        Farmer farmer = farmerRepository.findById(farmerId)
            .orElseThrow(() -> new RuntimeException("Farmer not found"));
        
        CallAlert alert = new CallAlert();
        alert.setFarmer(farmer);
        alert.setAlertType(alertType);
        alert.setPriority("HIGH");
        alert.setMessage(message);
        alert.setScheduledTime(LocalDateTime.now());
        
        alert = callAlertRepository.save(alert);
        
        // Make the call
        makeAlertCall(alert);
        
        return alert;
    }
    
    /**
     * Make the actual alert call via Twilio
     */
    private void makeAlertCall(CallAlert alert) {
        try {
            String twimlUrl = baseUrl + "/api/ivr/alert-message?alertId=" + alert.getId();
            String callSid = twilioService.makeVoiceCall(
                alert.getFarmer().getPhoneNumber(), 
                twimlUrl
            );
            
            alert.setCallSid(callSid);
            alert.setStatus("SENT");
            alert.setSentTime(LocalDateTime.now());
            callAlertRepository.save(alert);
            
        } catch (Exception e) {
            alert.setStatus("FAILED");
            alert.setFailureReason(e.getMessage());
            alert.setRetryCount(alert.getRetryCount() + 1);
            callAlertRepository.save(alert);
        }
    }
    
    /**
     * Retry failed alert calls
     */
    @Transactional
    public void retryFailedAlerts() {
        List<CallAlert> failedAlerts = callAlertRepository
            .findByStatusAndRetryCountLessThan("FAILED", 3);
        
        for (CallAlert alert : failedAlerts) {
            makeAlertCall(alert);
        }
    }
    
    /**
     * Send weather alert to multiple farmers
     */
    @Transactional
    public void sendWeatherAlert(String location, String weatherMessage) {
        List<Farmer> farmers = farmerRepository.findByLocation(location);
        
        for (Farmer farmer : farmers) {
            CallAlert alert = new CallAlert();
            alert.setFarmer(farmer);
            alert.setAlertType("WEATHER");
            alert.setPriority("HIGH");
            alert.setMessage(weatherMessage);
            alert.setScheduledTime(LocalDateTime.now());
            
            alert = callAlertRepository.save(alert);
            makeAlertCall(alert);
        }
    }
    
    /**
     * Send pest outbreak alert
     */
    @Transactional
    public void sendPestAlert(String location, String pestMessage) {
        List<Farmer> farmers = farmerRepository.findByLocation(location);
        
        for (Farmer farmer : farmers) {
            sendAlertCall(farmer.getId(), "PEST", pestMessage);
        }
    }
    
    /**
     * Generate TwiML for alert message
     */
    public String generateAlertTwiML(CallAlert alert) {
        String language = alert.getFarmer().getLanguage() != null ? 
            alert.getFarmer().getLanguage() : "hi";
        String voice = language.equals("hi") ? "Polly.Aditi" : "alice";
        
        String greeting = language.equals("hi") ? 
            "नमस्ते! यह कृषि एआई सेवा से एक महत्वपूर्ण सूचना है।" :
            "Hello! This is an important alert from Krishi AI Service.";
        
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
               "<Response>\n" +
               "    <Say voice=\"" + voice + "\">" + greeting + "</Say>\n" +
               "    <Pause length=\"1\"/>\n" +
               "    <Say voice=\"" + voice + "\">" + alert.getMessage() + "</Say>\n" +
               "    <Pause length=\"1\"/>\n" +
               "    <Say voice=\"" + voice + "\">धन्यवाद। Thank you.</Say>\n" +
               "</Response>";
    }
    
    /**
     * Get pending alerts
     */
    public List<CallAlert> getPendingAlerts() {
        return callAlertRepository.findByStatusAndScheduledTimeBefore(
            "PENDING", 
            LocalDateTime.now()
        );
    }
}
