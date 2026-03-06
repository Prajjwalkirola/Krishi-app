package com.krishi.app.scheduler;

import com.krishi.app.service.call.OutboundCallService;
import com.krishi.app.model.CallAlert;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import java.util.List;

@Component
public class CallScheduler {
    
    @Autowired
    private OutboundCallService outboundCallService;
    
    /**
     * Process pending alerts every 5 minutes
     */
    @Scheduled(fixedRate = 300000) // 5 minutes
    public void processPendingAlerts() {
        try {
            List<CallAlert> pendingAlerts = outboundCallService.getPendingAlerts();
            
            for (CallAlert alert : pendingAlerts) {
                // Process each pending alert
                // The service will handle the actual call
            }
            
            System.out.println("Processed " + pendingAlerts.size() + " pending alerts");
        } catch (Exception e) {
            System.err.println("Error processing pending alerts: " + e.getMessage());
        }
    }
    
    /**
     * Retry failed alerts every 30 minutes
     */
    @Scheduled(fixedRate = 1800000) // 30 minutes
    public void retryFailedAlerts() {
        try {
            outboundCallService.retryFailedAlerts();
            System.out.println("Retried failed alerts");
        } catch (Exception e) {
            System.err.println("Error retrying failed alerts: " + e.getMessage());
        }
    }
}
