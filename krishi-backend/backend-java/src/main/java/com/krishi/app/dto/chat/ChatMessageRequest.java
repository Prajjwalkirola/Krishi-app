package com.krishi.app.dto.chat;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public class ChatMessageRequest {

    @NotBlank(message = "Message is required")
    @Size(max = 1000, message = "Message must not exceed 1000 characters")
    private String message;

    private String pageContext = "dashboard"; // e.g., "dashboard", "prediction", "crop"

    private String sessionId;

    // Constructors
    public ChatMessageRequest() {
    }

    public ChatMessageRequest(String message, String pageContext, String sessionId) {
        this.message = message;
        this.pageContext = pageContext;
        this.sessionId = sessionId;
    }

    // Getters & Setters
    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
    }

    public String getPageContext() {
        return pageContext;
    }

    public void setPageContext(String pageContext) {
        this.pageContext = pageContext;
    }

    public String getSessionId() {
        return sessionId;
    }

    public void setSessionId(String sessionId) {
        this.sessionId = sessionId;
    }
}
