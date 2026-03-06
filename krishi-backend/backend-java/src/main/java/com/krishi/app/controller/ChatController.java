package com.krishi.app.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import com.krishi.app.dto.chat.ChatMessageRequest;
import com.krishi.app.service.chat.ChatService;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;

@RestController
@RequestMapping("/api/chat")
public class ChatController {

    @Autowired
    private ChatService chatService;

    @PostMapping("/message")
    public ResponseEntity<?> sendMessage(@Valid @RequestBody ChatMessageRequest request, HttpServletRequest httpRequest) {
        return chatService.processMessage(request, httpRequest);
    }

    @GetMapping("/history")
    public ResponseEntity<?> getChatHistory(
            @RequestParam(defaultValue = "dashboard") String pageContext,
            @RequestParam(defaultValue = "10") int limit,
            HttpServletRequest httpRequest) {
        return chatService.getChatHistory(pageContext, limit, httpRequest);
    }

    @DeleteMapping("/history")
    public ResponseEntity<?> clearChatHistory(
            @RequestParam(defaultValue = "dashboard") String pageContext,
            HttpServletRequest httpRequest) {
        return chatService.clearChatHistory(pageContext, httpRequest);
    }

    @PostMapping("/session/start")
    public ResponseEntity<?> startSession(
            @RequestParam(defaultValue = "dashboard") String pageContext,
            HttpServletRequest httpRequest) {
        return chatService.startSession(pageContext, httpRequest);
    }

    @PostMapping("/session/end")
    public ResponseEntity<?> endSession(@RequestParam String sessionId) {
        return chatService.endSession(sessionId);
    }
}
