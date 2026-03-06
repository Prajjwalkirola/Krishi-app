package com.krishi.app.dto.call;

public class IncomingCallDTO {
    private String callSid;
    private String from;
    private String to;
    private String callStatus;
    private String direction;
    
    // Getters and Setters
    public String getCallSid() { return callSid; }
    public void setCallSid(String callSid) { this.callSid = callSid; }
    
    public String getFrom() { return from; }
    public void setFrom(String from) { this.from = from; }
    
    public String getTo() { return to; }
    public void setTo(String to) { this.to = to; }
    
    public String getCallStatus() { return callStatus; }
    public void setCallStatus(String callStatus) { this.callStatus = callStatus; }
    
    public String getDirection() { return direction; }
    public void setDirection(String direction) { this.direction = direction; }
}
