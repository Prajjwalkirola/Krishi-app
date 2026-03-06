package com.krishi.app.service.call;

import com.krishi.app.model.*;
import com.krishi.app.repository.*;
import com.krishi.app.dto.call.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.time.LocalDateTime;
import java.time.Duration;
import java.util.List;
import java.util.Optional;

@Service
public class CallService {
    
    @Autowired
    private CallSessionRepository callSessionRepository;
    
    @Autowired
    private CallLogRepository callLogRepository;
    
    @Autowired
    private FarmerRepository farmerRepository;
    
    @Transactional
    public CallSession createCallSession(String callSid, String phoneNumber) {
        CallSession session = new CallSession();
        session.setCallSid(callSid);
        session.setPhoneNumber(phoneNumber);
        session.setCurrentMenu("MAIN");
        session.setLanguage("hi");
        
        // Try to find farmer by phone number
        Optional<Farmer> farmerOpt = farmerRepository.findByPhoneNumber(phoneNumber);
        farmerOpt.ifPresent(session::setFarmer);
        
        return callSessionRepository.save(session);
    }
    
    @Transactional
    public CallSession updateCallSession(String callSid, String menu, String query, String response) {
        Optional<CallSession> sessionOpt = callSessionRepository.findByCallSid(callSid);
        if (sessionOpt.isPresent()) {
            CallSession session = sessionOpt.get();
            if (menu != null) session.setCurrentMenu(menu);
            if (query != null) session.setLastQuery(query);
            if (response != null) session.setLastResponse(response);
            return callSessionRepository.save(session);
        }
        return null;
    }
    
    @Transactional
    public void endCallSession(String callSid) {
        Optional<CallSession> sessionOpt = callSessionRepository.findByCallSid(callSid);
        if (sessionOpt.isPresent()) {
            CallSession session = sessionOpt.get();
            session.setStatus("COMPLETED");
            session.setEndTime(LocalDateTime.now());
            
            Duration duration = Duration.between(session.getStartTime(), session.getEndTime());
            session.setDuration((int) duration.getSeconds());
            
            callSessionRepository.save(session);
            
            // Create call log
            createCallLog(session);
        }
    }
    
    @Transactional
    public void createCallLog(CallSession session) {
        CallLog log = new CallLog();
        log.setCallSid(session.getCallSid());
        log.setPhoneNumber(session.getPhoneNumber());
        log.setFarmer(session.getFarmer());
        log.setCallType("INBOUND");
        log.setCallPurpose(session.getCurrentMenu());
        log.setStatus(session.getStatus());
        log.setDuration(session.getDuration());
        log.setCallTime(session.getStartTime());
        log.setSummary("Call completed via IVR menu: " + session.getCurrentMenu());
        
        callLogRepository.save(log);
    }
    
    public Optional<CallSession> getActiveSession(String callSid) {
        return callSessionRepository.findByCallSid(callSid);
    }
    
    public List<CallLog> getCallHistory(Long farmerId) {
        return callLogRepository.findByFarmerIdOrderByCallTimeDesc(farmerId);
    }
    
    public List<CallLog> getRecentCalls(int limit) {
        return callLogRepository.findTopNByOrderByCallTimeDesc(limit);
    }
}
