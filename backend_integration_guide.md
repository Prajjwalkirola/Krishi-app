# Mobile and Web Integration Guide for Krishi Sahayak Backend

## Overview

This guide explains how to integrate mobile and web applications with the Krishi Sahayak backend, with particular focus on authentication based on HTTP-only cookies.

## Authentication Architecture

The backend uses an HTTP-only cookie-based authentication approach:

- **JWT token stored in HTTP-only cookies**
- **No client-side token storage**
- **Automatic cookie management by browser/web client**
- **CSRF protection if needed**

### Advantages of this approach:

- Protection against XSS attacks
- Automatic session management
- No manual token storage
- Compatible with modern browsers

## Web Integration

### Frontend Configuration

For web applications (React, Vue, Angular), integration is simplified as browsers automatically handle cookies.

#### Exemple avec Fetch API :

```javascript
// Login
const login = async (username, password) => {
  const response = await fetch("http://localhost:8080/auth/login", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    credentials: "include", // Important : inclut les cookies
    body: JSON.stringify({ username, password }),
  });

  if (response.ok) {
    // Cookie automatiquement stocké par le navigateur
    return await response.json();
  }
  throw new Error("Login failed");
};

// Appel d'API protégé
const getUserProfile = async () => {
  const response = await fetch("http://localhost:8080/api/user/profile", {
    method: "GET",
    credentials: "include", // Inclut automatiquement le cookie de session
  });

  if (response.ok) {
    return await response.json();
  }
  throw new Error("Unauthorized");
};
```

#### Example with Axios:

```javascript
import axios from "axios";

// Configuration globale
axios.defaults.baseURL = "http://localhost:8080";
axios.defaults.withCredentials = true; // Active l'envoi des cookies

// Login
const login = async (username, password) => {
  try {
    const response = await axios.post("/auth/login", {
      username,
      password,
    });
    return response.data;
  } catch (error) {
    throw error;
  }
};

// Appel d'API protégé
const getUserProfile = async () => {
  try {
    const response = await axios.get("/api/user/profile");
    return response.data;
  } catch (error) {
    throw error;
  }
};
```

### Gestion des Erreurs d'Authentification

```javascript
const handleApiError = (error) => {
  if (error.response?.status === 401) {
    // Redirection vers la page de login
    window.location.href = "/login";
  } else if (error.response?.status === 403) {
    // Accès refusé
    alert("Accès non autorisé");
  }
};
```

## Intégration Mobile

### Configuration côté Mobile

Pour les applications mobiles, la gestion des cookies nécessite une configuration spécifique du client HTTP.

#### Flutter avec Dio (Recommandé)

```dart
import 'package:dio/dio.dart';
import 'package:dio_cookie_manager/dio_cookie_manager.dart';
import 'package:cookie_jar/cookie_jar.dart';

class ApiService {
  late Dio _dio;
  late CookieJar _cookieJar;
  late CookieManager _cookieManager;

  ApiService() {
    _cookieJar = CookieJar();
    _cookieManager = CookieManager(_cookieJar);

    _dio = Dio(BaseOptions(
      baseUrl: 'http://localhost:8080',
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 10),
    ));

    // Ajout du gestionnaire de cookies
    _dio.interceptors.add(_cookieManager);

    // Intercepteur pour gérer les erreurs d'auth
    _dio.interceptors.add(InterceptorsWrapper(
      onError: (DioException error, ErrorInterceptorHandler handler) {
        if (error.response?.statusCode == 401) {
          // Redirection vers login
          navigatorKey.currentState?.pushReplacementNamed('/login');
        }
        handler.next(error);
      },
    ));
  }

  // Login
  Future<Map<String, dynamic>> login(String username, String password) async {
    try {
      final response = await _dio.post('/auth/login', data: {
        'username': username,
        'password': password,
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  // Appel d'API protégé
  Future<Map<String, dynamic>> getUserProfile() async {
    try {
      final response = await _dio.get('/api/user/profile');
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  // Logout
  Future<void> logout() async {
    try {
      await _dio.post('/auth/logout');
      // Nettoyer les cookies locaux
      await _cookieJar.deleteAll();
    } catch (error) {
      throw error;
    }
  }
}
```

#### Configuration dans pubspec.yaml :

```yaml
dependencies:
  dio: ^5.0.0
  dio_cookie_manager: ^3.0.0
  cookie_jar: ^4.0.0
```

#### Android avec OkHttp

```kotlin
import okhttp3.CookieJar
import okhttp3.HttpUrl
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

class ApiClient {
    private lateinit var retrofit: Retrofit
    private lateinit var cookieJar: CookieJar

    init {
        // Configuration du cookie jar
        cookieJar = object : CookieJar {
            private val cookieStore = mutableMapOf<String, List<Cookie>>()

            override fun saveFromResponse(url: HttpUrl, cookies: List<Cookie>) {
                cookieStore[url.host] = cookies
            }

            override fun loadForRequest(url: HttpUrl): List<Cookie> {
                return cookieStore[url.host] ?: emptyList()
            }
        }

        val client = OkHttpClient.Builder()
            .cookieJar(cookieJar)
            .addInterceptor { chain ->
                val request = chain.request()
                val response = chain.proceed(request)

                if (response.code == 401) {
                    // Redirection vers login
                    // TODO: Implémenter la logique de redirection
                }

                response
            }
            .build()

        retrofit = Retrofit.Builder()
            .baseUrl("http://localhost:8080")
            .client(client)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
    }

    fun <T> createService(serviceClass: Class<T>): T {
        return retrofit.create(serviceClass)
    }

    fun clearCookies() {
        // Nettoyer tous les cookies
        cookieJar.saveFromResponse(HttpUrl.parse("http://localhost:8080")!!, emptyList())
    }
}
```

#### iOS avec URLSession

```swift
import Foundation

class ApiService {
    private let baseURL = "http://localhost:8080"
    private let session: URLSession

    init() {
        let configuration = URLSessionConfiguration.default
        // Configuration pour gérer automatiquement les cookies
        configuration.httpCookieAcceptPolicy = .always
        configuration.httpCookieStorage = HTTPCookieStorage.shared

        session = URLSession(configuration: configuration)
    }

    func login(username: String, password: String) async throws -> [String: Any] {
        let url = URL(string: "\(baseURL)/auth/login")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")

        let body = ["username": username, "password": password]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)

        let (data, response) = try await session.data(for: request)

        guard let httpResponse = response as? HTTPURLResponse else {
            throw ApiError.invalidResponse
        }

        if httpResponse.statusCode == 401 {
            throw ApiError.unauthorized
        }

        return try JSONSerialization.jsonObject(with: data) as? [String: Any] ?? [:]
    }

    func getUserProfile() async throws -> [String: Any] {
        let url = URL(string: "\(baseURL)/api/user/profile")!
        var request = URLRequest(url: url)
        request.httpMethod = "GET"

        let (data, response) = try await session.data(for: request)

        guard let httpResponse = response as? HTTPURLResponse else {
            throw ApiError.invalidResponse
        }

        if httpResponse.statusCode == 401 {
            throw ApiError.unauthorized
        }

        return try JSONSerialization.jsonObject(with: data) as? [String: Any] ?? [:]
    }

    func logout() async throws {
        let url = URL(string: "\(baseURL)/auth/logout")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"

        let (_, response) = try await session.data(for: request)

        guard let httpResponse = response as? HTTPURLResponse,
              httpResponse.statusCode == 200 else {
            throw ApiError.logoutFailed
        }

        // Nettoyer les cookies
        HTTPCookieStorage.shared.cookies?.forEach { cookie in
            HTTPCookieStorage.shared.deleteCookie(cookie)
        }
    }
}

enum ApiError: Error {
    case invalidResponse
    case unauthorized
    case logoutFailed
}
```

## Gestion des Sessions

### Expiration des Sessions

Le backend gère automatiquement l'expiration des sessions côté serveur. Les clients doivent :

1. **Gérer les erreurs 401** : Rediriger vers la page de login
2. **Nettoyer les cookies locaux** lors du logout
3. **Vérifier la validité** avant les appels importants

### Persistance des Sessions

- **Web** : Automatique via les cookies du navigateur
- **Mobile** : Persister les cookies dans le stockage local si nécessaire

## Sécurité

### Recommandations

1. **Utiliser HTTPS** en production
2. **Configurer les cookies sécurisés** :
   - `Secure` flag en HTTPS
   - `HttpOnly` flag (déjà configuré)
   - `SameSite` policy appropriée

3. **Implémenter le refresh token** si nécessaire
4. **Valider les certificats SSL**
5. **Gérer les timeouts de session**

### Configuration Backend Requise

Assurez-vous que le backend configure correctement les cookies :

```python
# Exemple FastAPI
from fastapi import Response

@app.post("/auth/login")
async def login(response: Response):
    # Logique d'authentification
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=True,  # En production
        samesite="strict"
    )
    return {"message": "Login successful"}
```

## Tests d'Intégration

### Tests Web

```javascript
// Test de login
describe("Authentication", () => {
  it("should login successfully", async () => {
    const response = await fetch("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({ username: "test", password: "test" }),
    });
    expect(response.ok).toBe(true);
  });
});
```

### Tests Mobile

```dart
// Test Flutter
test('Login should set cookies', () async {
  final apiService = ApiService();
  await apiService.login('test', 'test');

  // Vérifier que les cookies sont stockés
  final cookies = await apiService.getCookies();
  expect(cookies.isNotEmpty, true);
});
```

## Dépannage

### Problèmes Courants

1. **Cookies non envoyés** : Vérifier `credentials: 'include'` (web) ou le CookieManager (mobile)
2. **Erreur 401** : Vérifier l'expiration du token ou la configuration CORS
3. **Cookies non persistés** : Vérifier la configuration du CookieJar
4. **Problèmes HTTPS** : S'assurer que les cookies ont le flag `secure`

### Debug

- **Web** : Utiliser les outils de développement pour inspecter les cookies
- **Mobile** : Logger les cookies reçus et envoyés
- **Backend** : Vérifier les logs d'authentification

## Conclusion

Cette approche d'authentification basée sur les cookies HTTP-only offre une sécurité renforcée et une intégration simplifiée pour les applications web. Pour les applications mobiles, l'utilisation de bibliothèques HTTP appropriées avec gestion des cookies est essentielle pour maintenir la compatibilité avec l'architecture backend.
