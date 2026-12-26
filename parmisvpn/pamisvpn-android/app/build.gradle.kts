plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

// The value is informational only. Source archives without .git simply report "unknown".
val vcsCommit = providers.exec {
    commandLine("git", "rev-parse", "HEAD")
    workingDir(rootDir)
}.standardOutput.asText.getOrElse("unknown").trim()
val vcsCommitLiteral = vcsCommit.replace("\\", "\\\\").replace("\"", "\\\"")

android {
    namespace = "com.pamisvpn.app"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.pamisvpn.app"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "1.0.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        buildConfigField("String", "PAMIS_VCS_COMMIT", "\"$vcsCommitLiteral\"")

        // هسته Xray برای این ABIها در libv2ray.aar موجود است
        // x86_64 is included so the same AAR can be exercised by an x86_64 CI emulator.
        ndk { abiFilters += listOf("arm64-v8a", "armeabi-v7a", "x86_64") }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            // اگر کلید امضای اختصاصی ندارید، با کلید debug امضا می‌شود تا APK قابل نصب باشد.
            // برای انتشار جدی، keystore بسازید و در GitHub Secrets بگذارید (README را ببینید).
            signingConfig = signingConfigs.getByName("debug")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    packaging {
        jniLibs { useLegacyPackaging = true }
        resources.excludes += "/META-INF/{AL2.0,LGPL2.1}"
    }

    lint { abortOnError = false; checkReleaseBuilds = false }

    testOptions {
        unitTests.isReturnDefaultValues = true
    }

    // geoip.dat / geosite.dat فشرده نشوند (سریع‌تر کپی می‌شوند)
    androidResources { noCompress += listOf("dat") }
}

dependencies {
    // هسته Xray (gomobile) — توسط workflow در app/libs/libv2ray.aar دانلود می‌شود
    implementation(fileTree(mapOf("dir" to "libs", "include" to listOf("*.aar", "*.jar"))))

    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.7")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")

    val composeBom = platform("androidx.compose:compose-bom:2024.11.00")
    implementation(composeBom)
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-graphics")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")

    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20240303")

    androidTestImplementation("androidx.test:core:1.6.1")
    androidTestImplementation("androidx.test:runner:1.6.2")
    androidTestImplementation("androidx.test:rules:1.6.1")
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
    androidTestImplementation("androidx.compose.ui:ui-test-junit4:1.7.6")
    debugAndroidTestImplementation("androidx.compose.ui:ui-test-manifest:1.7.6")
}
