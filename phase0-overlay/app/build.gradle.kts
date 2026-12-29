plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "app.devtab"
    compileSdk = 35

    defaultConfig {
        applicationId = "app.devtab"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1"
    }

    // Test-only CI key stored outside git, so CI debug APKs share one signature and install over old ones.
    // Never used for production release signing. Without these env vars, local debug signing is unchanged.
    val testKeystoreFile = System.getenv("DEVTAB_KEYSTORE_FILE")
    if (!testKeystoreFile.isNullOrBlank()) {
        signingConfigs.getByName("debug") {
            storeFile = file(testKeystoreFile)
            storePassword = System.getenv("DEVTAB_KEYSTORE_PASSWORD")
            keyAlias = System.getenv("DEVTAB_KEY_ALIAS")
            keyPassword = System.getenv("DEVTAB_KEY_PASSWORD")
        }
    }

    buildFeatures { compose = true }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2025.04.01"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.activity:activity-compose:1.10.1")
    implementation("dev.chrisbanes.haze:haze:1.6.0")
    testImplementation("junit:junit:4.13.2")
}
