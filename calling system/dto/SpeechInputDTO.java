package com.krishi.app.dto.call;

public class SpeechInputDTO {
    private String callSid;
    private String speechResult;
    private Float confidence;
    private String language;
    
    // Getters and Setters
    public String getCallSid() { return callSid; }
    public void setCallSid(String callSid) { this.callSid = callSid; }
    
    public String getSpeechResult() { return speechResult; }
    public void setSpeechResult(String speechResult) { this.speechResult = speechResult; }
    
    public Float getConfidence() { return confidence; }
    public void setConfidence(Float confidence) { this.confidence = confidence; }
    
    public String getLanguage() { return language; }
    public void setLanguage(String language) { this.language = language; }
}
