package com.krishi.app.service.auth;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import com.krishi.app.dto.auth.LoginRequest;
import com.krishi.app.dto.auth.RegisterRequest;
import com.krishi.app.model.User;
import com.krishi.app.repository.UserRepository;

import jakarta.servlet.http.Cookie;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.security.SecureRandom;
import java.time.Instant;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class AuthService {

    @Autowired
    private UserRepository userRepository;

    @Autowired
    private PasswordEncoder passwordEncoder;

    @Autowired
    private JwtService jwtService;

    private final Map<String, OtpEntry> otpStore = new ConcurrentHashMap<>();
    private static final SecureRandom OTP_RANDOM = new SecureRandom();
    private static final int OTP_EXPIRY_SECONDS = 300; // 5 minutes

    public ResponseEntity<?> register(RegisterRequest request, HttpServletResponse response) {
        try {
            // Check if user already exists
            if (userRepository.findByUsername(request.getUsername()).isPresent()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Username already exists"));
            }

            if (userRepository.findByEmail(request.getEmail()).isPresent()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Email already exists"));
            }

            // Create new user
            User user = new User();
            user.setUsername(request.getUsername());
            user.setPassword(passwordEncoder.encode(request.getPassword()));
            user.setEmail(request.getEmail());
            user.setFullName(request.getFullName());
            user.setPhone(request.getPhone());
            user.setActive(true);

            User savedUser = userRepository.save(user);

            // Generate JWT token
            String token = jwtService.generateToken(savedUser.getUsername());

            // Set HTTP-only cookie
            Cookie cookie = new Cookie("session_token", token);
            cookie.setHttpOnly(true);
            cookie.setSecure(false); // Set to true in production with HTTPS
            cookie.setPath("/");
            cookie.setMaxAge(24 * 60 * 60); // 24 hours
            response.addCookie(cookie);

            Map<String, Object> responseBody = new HashMap<>();
            responseBody.put("message", "User registered successfully");
            responseBody.put("user", Map.of(
                    "id", savedUser.getId(),
                    "username", savedUser.getUsername(),
                    "email", savedUser.getEmail(),
                    "fullName", savedUser.getFullName()));

            return ResponseEntity.ok(responseBody);

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Registration failed"));
        }
    }

    public ResponseEntity<?> login(LoginRequest request, HttpServletResponse response) {
        try {
            Optional<User> userOpt = userRepository.findByUsername(request.getUsername());

            if (userOpt.isEmpty() || !passwordEncoder.matches(request.getPassword(), userOpt.get().getPassword())) {
                return ResponseEntity.badRequest().body(Map.of("error", "Invalid credentials"));
            }

            User user = userOpt.get();

            if (!user.isActive()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Account is deactivated"));
            }

            // Generate JWT token
            String token = jwtService.generateToken(user.getUsername());

            // Set HTTP-only cookie
            Cookie cookie = new Cookie("session_token", token);
            cookie.setHttpOnly(true);
            cookie.setSecure(false); // Set to true in production with HTTPS
            cookie.setPath("/");
            cookie.setMaxAge(24 * 60 * 60); // 24 hours
            response.addCookie(cookie);

            Map<String, Object> responseBody = new HashMap<>();
            responseBody.put("message", "Login successful");
            responseBody.put("user", Map.of(
                    "id", user.getId(),
                    "username", user.getUsername(),
                    "email", user.getEmail(),
                    "fullName", user.getFullName()));

            return ResponseEntity.ok(responseBody);

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Login failed"));
        }
    }

    public ResponseEntity<?> logout(HttpServletResponse response) {
        try {
            // Clear the session cookie
            Cookie cookie = new Cookie("session_token", "");
            cookie.setHttpOnly(true);
            cookie.setSecure(false);
            cookie.setPath("/");
            cookie.setMaxAge(0); // Expire immediately
            response.addCookie(cookie);

            return ResponseEntity.ok(Map.of("message", "Logout successful"));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Logout failed"));
        }
    }

    public ResponseEntity<?> getCurrentUser(HttpServletRequest request) {
        try {
            // Extract JWT token from cookie
            Cookie[] cookies = request.getCookies();
            String token = null;
            if (cookies != null) {
                for (Cookie cookie : cookies) {
                    if ("session_token".equals(cookie.getName())) {
                        token = cookie.getValue();
                        break;
                    }
                }
            }

            if (token == null || token.isEmpty()) {
                return ResponseEntity.status(401).body(Map.of("error", "No authentication token found"));
            }

            // Validate token
            String username = jwtService.extractUsername(token);
            if (username == null || !jwtService.validateToken(token, username)) {
                return ResponseEntity.status(401).body(Map.of("error", "Invalid or expired token"));
            }

            // Fetch user from database
            Optional<User> userOpt = userRepository.findByUsername(username);
            if (userOpt.isEmpty()) {
                return ResponseEntity.status(401).body(Map.of("error", "User not found"));
            }

            User user = userOpt.get();
            if (!user.isActive()) {
                return ResponseEntity.status(401).body(Map.of("error", "Account is deactivated"));
            }

            // Return user details
            Map<String, Object> userDetails = new HashMap<>();
            userDetails.put("id", user.getId());
            userDetails.put("username", user.getUsername());
            userDetails.put("email", user.getEmail());
            userDetails.put("fullName", user.getFullName());
            userDetails.put("phone", user.getPhone());

            return ResponseEntity.ok(userDetails);

        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", "Failed to retrieve current user"));
        }
    }

    public ResponseEntity<?> requestOtp(String phone) {
        try {
            if (phone == null || phone.isBlank()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Phone number is required"));
            }

            String normalizedPhone = phone.trim();
            String otp = String.format("%06d", OTP_RANDOM.nextInt(1_000_000));
            otpStore.put(normalizedPhone, new OtpEntry(otp, Instant.now().plusSeconds(OTP_EXPIRY_SECONDS)));

            Map<String, Object> result = new HashMap<>();
            result.put("message", "OTP generated successfully");
            result.put("expiresInSec", OTP_EXPIRY_SECONDS);
            // For development/testing only. Replace with SMS provider integration in production.
            result.put("otp", otp);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to generate OTP"));
        }
    }

    public ResponseEntity<?> verifyOtp(String phone, String otp, HttpServletResponse response) {
        try {
            if (phone == null || phone.isBlank() || otp == null || otp.isBlank()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Phone and OTP are required"));
            }

            String normalizedPhone = phone.trim();
            OtpEntry entry = otpStore.get(normalizedPhone);
            if (entry == null || Instant.now().isAfter(entry.getExpiresAt()) || !entry.getCode().equals(otp.trim())) {
                return ResponseEntity.badRequest().body(Map.of("error", "Invalid or expired OTP"));
            }

            otpStore.remove(normalizedPhone);

            User user = userRepository.findByPhone(normalizedPhone).orElseGet(() -> {
                User newUser = new User();
                String username = "farmer_" + normalizedPhone.replaceAll("[^0-9]", "");
                if (username.length() < 3) {
                    username = "farmer_user";
                }
                String email = username + "@otp.local";
                int suffix = 1;
                while (userRepository.findByUsername(username).isPresent()) {
                    username = "farmer_" + normalizedPhone.replaceAll("[^0-9]", "") + "_" + suffix++;
                }
                while (userRepository.findByEmail(email).isPresent()) {
                    email = username + "_" + suffix++ + "@otp.local";
                }

                newUser.setUsername(username);
                newUser.setEmail(email);
                newUser.setPhone(normalizedPhone);
                newUser.setPassword(passwordEncoder.encode("otp_user_" + normalizedPhone));
                newUser.setFullName("Farmer " + normalizedPhone);
                newUser.setActive(true);
                return userRepository.save(newUser);
            });

            String token = jwtService.generateToken(user.getUsername());
            Cookie cookie = new Cookie("session_token", token);
            cookie.setHttpOnly(true);
            cookie.setSecure(false);
            cookie.setPath("/");
            cookie.setMaxAge(24 * 60 * 60);
            response.addCookie(cookie);

            Map<String, Object> body = new HashMap<>();
            body.put("message", "OTP verification successful");
            body.put("user", Map.of(
                    "id", user.getId(),
                    "username", user.getUsername(),
                    "email", user.getEmail(),
                    "fullName", user.getFullName(),
                    "phone", user.getPhone()
            ));

            return ResponseEntity.ok(body);
        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "OTP verification failed"));
        }
    }

    private static class OtpEntry {
        private final String code;
        private final Instant expiresAt;

        private OtpEntry(String code, Instant expiresAt) {
            this.code = code;
            this.expiresAt = expiresAt;
        }

        private String getCode() {
            return code;
        }

        private Instant getExpiresAt() {
            return expiresAt;
        }
    }
}
