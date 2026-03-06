package com.krishi.app.controller;

import com.krishi.app.model.*;
import com.krishi.app.service.call.*;
import com.krishi.app.dto.call.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.List;
import java.util.Map;
import java.util.HashMap;

@RestController
@RequestMapping("/api/calls")
public class CallController {

    @Autowired
    private CallService callService;
    
    @Autowired
    private OutboundCallService outboundCallService;

    /**
     * Get call history for a farmer
     */
    @GetMapping("/history/{farmerId}")
    public ResponseEntity<List<CallLog>> getCallHistory(@PathVariable("farmerId") Long farmerId) {
        List<CallLog> history = callService.getCallHistory(farmerId);
        return ResponseEntity.ok(history);
    }

    /**
     * Get recent calls
     */
    @GetMapping("/recent")
    public ResponseEntity<List<CallLog>> getRecentCalls(
            @RequestParam(name = "limit", defaultValue = "10") int limit) {
        List<CallLog> calls = callService.getRecentCalls(limit);
        return ResponseEntity.ok(calls);
    }

    /**
     * Schedule an alert call
     */
    @PostMapping("/alert")
    public ResponseEntity<Map<String, Object>> scheduleAlert(
            @RequestBody AlertCallRequestDTO request) {
        try {
            CallAlert alert = outboundCallService.scheduleAlertCall(request);
            
            Map<String, Object> response = new HashMap<>();
            response.put("success", true);
            response.put("alertId", alert.getId());
            response.put("status", alert.getStatus());
            response.put("message", "Alert scheduled successfully");
            
            return ResponseEntity.ok(response);
        } catch (Exception e) {
            Map<String, Object> response = new HashMap<>();
            response.put("success", false);
            response.put("error", e.getMessage());
            return ResponseEntity.badRequest().body(response);
        }
    }

    /**
     * Send immediate weather alert
     */
    @PostMapping("/weather-alert")
    public ResponseEntity<Map<String, Object>> sendWeatherAlert(
            @RequestParam("location") String location,
            @RequestParam("message") String message) {
        try {
            outboundCallService.sendWeatherAlert(location, message);
            
            Map<String, Object> response = new HashMap<>();
            response.put("success", true);
            response.put("message", "Weather alerts sent to farmers in " + location);
            
            return ResponseEntity.ok(response);
        } catch (Exception e) {
            Map<String, Object> response = new HashMap<>();
            response.put("success", false);
            response.put("error", e.getMessage());
            return ResponseEntity.badRequest().body(response);
        }
    }

    /**
     * Send pest outbreak alert
     */
    @PostMapping("/pest-alert")
    public ResponseEntity<Map<String, Object>> sendPestAlert(
            @RequestParam("location") String location,
            @RequestParam("message") String message) {
        try {
            outboundCallService.sendPestAlert(location, message);
            
            Map<String, Object> response = new HashMap<>();
            response.put("success", true);
            response.put("message", "Pest alerts sent to farmers in " + location);
            
            return ResponseEntity.ok(response);
        } catch (Exception e) {
            Map<String, Object> response = new HashMap<>();
            response.put("success", false);
            response.put("error", e.getMessage());
            return ResponseEntity.badRequest().body(response);
        }
    }

    /**
     * Get call analytics
     */
    @GetMapping("/analytics")
    public ResponseEntity<Map<String, Object>> getAnalytics() {
        Map<String, Object> analytics = new HashMap<>();
        
        List<CallLog> recentCalls = callService.getRecentCalls(100);
        
        analytics.put("totalCalls", recentCalls.size());
        analytics.put("inboundCalls", recentCalls.stream()
            .filter(c -> "INBOUND".equals(c.getCallType())).count());
        analytics.put("outboundCalls", recentCalls.stream()
            .filter(c -> "OUTBOUND".equals(c.getCallType())).count());
        analytics.put("averageDuration", recentCalls.stream()
            .mapToInt(c -> c.getDuration() != null ? c.getDuration() : 0)
            .average().orElse(0));
        
        return ResponseEntity.ok(analytics);
    }

    /**
     * Retry failed alerts
     */
    @PostMapping("/retry-failed")
    public ResponseEntity<Map<String, Object>> retryFailedAlerts() {
        try {
            outboundCallService.retryFailedAlerts();
            
            Map<String, Object> response = new HashMap<>();
            response.put("success", true);
            response.put("message", "Retrying failed alerts");
            
            return ResponseEntity.ok(response);
        } catch (Exception e) {
            Map<String, Object> response = new HashMap<>();
            response.put("success", false);
            response.put("error", e.getMessage());
            return ResponseEntity.badRequest().body(response);
        }
    }
}
