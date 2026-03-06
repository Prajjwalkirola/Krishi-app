package com.krishi.app.model;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "call_logs")
public class CallLog {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false)
    private String callSid;
    
    @Column(nullable = false)
    private String phoneNumber;
    
    @ManyToOne
    @JoinColumn(name = "farmer_id")
    private Farmer farmer;
    
    @Column(nullable = false)
    private String callType; // INBOUND, OUTBOUND
    
    @Column(nullable = false)
    private String callPurpose; // WEATHER, CROP_ADVICE, DISEASE, AI_ADVISOR, ALERT
    
    private String status; // COMPLETED, FAILED, NO_ANSWER, BUSY
    
    private Integer duration; // in seconds
    
    @Column(columnDefinition = "TEXT")
    private String summary;
    
    @Column(columnDefinition = "TEXT")
    private String queries;
    
    @Column(columnDefinition = "TEXT")
    private String responses;
    
    private LocalDateTime callTime;
    private LocalDateTime createdAt;
    
    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        if (callTime == null) {
            callTime = LocalDateTime.now();
        }
    }

    // Getters and Setters
    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    
    public String getCallSid() { return callSid; }
    public void setCallSid(String callSid) { this.callSid = callSid; }
    
    public String getPhoneNumber() { return phoneNumber; }
    public void setPhoneNumber(String phoneNumber) { this.phoneNumber = phoneNumber; }
    
    public Farmer getFarmer() { return farmer; }
    public void setFarmer(Farmer farmer) { this.farmer = farmer; }
    
    public String getCallType() { return callType; }
    public void setCallType(String callType) { this.callType = callType; }
    
    public String getCallPurpose() { return callPurpose; }
    public void setCallPurpose(String callPurpose) { this.callPurpose = callPurpose; }
    
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
    
    public Integer getDuration() { return duration; }
    public void setDuration(Integer duration) { this.duration = duration; }
    
    public String getSummary() { return summary; }
    public void setSummary(String summary) { this.summary = summary; }
    
    public String getQueries() { return queries; }
    public void setQueries(String queries) { this.queries = queries; }
    
    public String getResponses() { return responses; }
    public void setResponses(String responses) { this.responses = responses; }
    
    public LocalDateTime getCallTime() { return callTime; }
    public void setCallTime(LocalDateTime callTime) { this.callTime = callTime; }
    
    public LocalDateTime getCreatedAt() { return createdAt; }
}
