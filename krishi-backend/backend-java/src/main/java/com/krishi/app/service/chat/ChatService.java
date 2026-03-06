package com.krishi.app.service.chat;

import jakarta.servlet.http.Cookie;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import com.krishi.app.dto.chat.ChatMessageRequest;
import com.krishi.app.model.ChatHistory;
import com.krishi.app.model.AiSession;
import com.krishi.app.model.User;
import com.krishi.app.repository.ChatHistoryRepository;
import com.krishi.app.repository.AiSessionRepository;
import com.krishi.app.repository.UserRepository;
import com.krishi.app.service.auth.JwtService;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

@Service
public class ChatService {

    @Autowired
    private ChatHistoryRepository chatHistoryRepository;

    @Autowired
    private AiSessionRepository aiSessionRepository;

    @Autowired
    private UserRepository userRepository;

    @Autowired
    private JwtService jwtService;

    @Autowired
    private RestTemplate restTemplate;

    @Value("${ml-service.url:http://localhost:8000}")
    private String mlServiceUrl;

    public ResponseEntity<?> processMessage(ChatMessageRequest request, HttpServletRequest httpRequest) {
        try {
            Optional<User> userOpt = resolveUser(httpRequest);
            if (userOpt.isEmpty()) {
                return ResponseEntity.status(401).body(Map.of("error", "Unauthorized"));
            }

            User user = userOpt.get();
            AiSession session = getOrCreateSession(user, request.getSessionId(), request.getPageContext());
            String aiResponse = getAIResponse(request.getMessage(), request.getPageContext());

            ChatHistory chatHistory = new ChatHistory();
            chatHistory.setUser(user);
            chatHistory.setUserMessage(request.getMessage());
            chatHistory.setAiResponse(aiResponse);
            chatHistory.setPageContext(request.getPageContext());
            chatHistoryRepository.save(chatHistory);

            session.setLastActivity(LocalDateTime.now());
            aiSessionRepository.save(session);

            Map<String, Object> response = new HashMap<>();
            response.put("message", aiResponse);
            response.put("sessionId", session.getSessionId());
            response.put("timestamp", LocalDateTime.now());

            return ResponseEntity.ok(response);

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to process message"));
        }
    }

    public ResponseEntity<?> getChatHistory(String pageContext, int limit, HttpServletRequest httpRequest) {
        try {
            Optional<User> userOpt = resolveUser(httpRequest);
            if (userOpt.isEmpty()) {
                return ResponseEntity.status(401).body(Map.of("error", "Unauthorized"));
            }

            List<ChatHistory> history = chatHistoryRepository
                    .findByUserIdAndPageContextOrderByCreatedAtDesc(userOpt.get().getId(), pageContext);

            if (limit > 0 && history.size() > limit) {
                history = history.subList(0, limit);
            }

            return ResponseEntity.ok(Map.of("history", history));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to retrieve chat history"));
        }
    }

    public ResponseEntity<?> clearChatHistory(String pageContext, HttpServletRequest httpRequest) {
        try {
            Optional<User> userOpt = resolveUser(httpRequest);
            if (userOpt.isEmpty()) {
                return ResponseEntity.status(401).body(Map.of("error", "Unauthorized"));
            }

            chatHistoryRepository.deleteByUserIdAndPageContext(userOpt.get().getId(), pageContext);
            return ResponseEntity.ok(Map.of("message", "Chat history cleared"));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to clear chat history"));
        }
    }

    public ResponseEntity<?> startSession(String pageContext, HttpServletRequest httpRequest) {
        try {
            Optional<User> userOpt = resolveUser(httpRequest);
            if (userOpt.isEmpty()) {
                return ResponseEntity.status(401).body(Map.of("error", "Unauthorized"));
            }

            AiSession session = new AiSession();
            session.setUser(userOpt.get());
            session.setSessionId(UUID.randomUUID().toString());
            session.setPageContext(pageContext);
            session.setActive(true);

            AiSession savedSession = aiSessionRepository.save(session);

            return ResponseEntity.ok(Map.of(
                    "sessionId", savedSession.getSessionId(),
                    "message", "Session started"));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to start session"));
        }
    }

    public ResponseEntity<?> endSession(String sessionId) {
        try {
            Optional<AiSession> sessionOpt = aiSessionRepository.findBySessionId(sessionId);
            if (sessionOpt.isEmpty()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Session not found"));
            }

            AiSession session = sessionOpt.get();
            session.setActive(false);
            aiSessionRepository.save(session);

            return ResponseEntity.ok(Map.of("message", "Session ended"));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to end session"));
        }
    }

    private AiSession getOrCreateSession(User user, String sessionId, String pageContext) {
        if (sessionId != null && !sessionId.isBlank()) {
            Optional<AiSession> existingSession = aiSessionRepository.findBySessionId(sessionId);
            if (existingSession.isPresent() && existingSession.get().isActive()) {
                return existingSession.get();
            }
        }

        Optional<AiSession> activeSession = aiSessionRepository
                .findByUserIdAndPageContextAndActive(user.getId(), pageContext, true);
        if (activeSession.isPresent()) {
            return activeSession.get();
        }

        AiSession newSession = new AiSession();
        newSession.setUser(user);
        newSession.setSessionId(UUID.randomUUID().toString());
        newSession.setPageContext(pageContext);
        newSession.setActive(true);

        return aiSessionRepository.save(newSession);
    }

    private String getAIResponse(String message, String pageContext) {
        try {
            String url = mlServiceUrl + "/ai/chat";

            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("message", message);
            requestBody.put("context", pageContext);

            Map<String, Object> response = restTemplate.postForObject(url, requestBody, Map.class);
            if (response == null) {
                return "I could not process your request right now. Please try again.";
            }

            Object msg = response.get("message");
            if (msg == null) {
                msg = response.get("response");
            }

            return msg != null ? msg.toString()
                    : "I could not process your request right now. Please try again.";

        } catch (Exception e) {
            return "Sorry, I'm having trouble processing your request right now. Please try again later.";
        }
    }

    private Optional<User> resolveUser(HttpServletRequest httpRequest) {
        try {
            String token = extractToken(httpRequest);
            if (token == null || token.isEmpty()) {
                return Optional.empty();
            }

            String username = jwtService.extractUsername(token);
            if (username == null || !jwtService.validateToken(token, username)) {
                return Optional.empty();
            }

            return userRepository.findByUsername(username);
        } catch (Exception e) {
            return Optional.empty();
        }
    }

    private String extractToken(HttpServletRequest request) {
        Cookie[] cookies = request.getCookies();
        if (cookies == null) {
            return null;
        }

        for (Cookie cookie : cookies) {
            if ("session_token".equals(cookie.getName())) {
                return cookie.getValue();
            }
        }

        return null;
    }
}
