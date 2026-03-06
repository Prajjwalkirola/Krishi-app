plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    // Flutter plugin MUST be after Android + Kotlin
    id("dev.flutter.flutter-gradle-plugin")
    // Firebase
    id("com.google.gms.google-services")
}

android {
    namespace = "com.example.krishi_app"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    buildFeatures {
        buildConfig = true
    }

    defaultConfig {
        applicationId = "com.example.krishi_app"
        minSdk = flutter.minSdkVersion
        targetSdk = flutter.targetSdkVersion
        versionCode = flutter.versionCode
        versionName = flutter.versionName
        buildConfigField("String", "KRISHI_TTS_TOKEN", "\"krishi_voice_token_2026\"")
    }

    buildTypes {
        debug {
            isMinifyEnabled = false
            isShrinkResources = false
        }

        release {
            isMinifyEnabled = false
            isShrinkResources = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }
}

flutter {
    source = "../.."
}

dependencies {
    // Firebase BOM (keeps versions in sync)
    implementation(platform("com.google.firebase:firebase-bom:32.7.0"))

    // Firebase Auth (login/signup)
    implementation("com.google.firebase:firebase-auth")
}
