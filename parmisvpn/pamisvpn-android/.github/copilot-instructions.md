# Instructions for Copilot coding agent

This repository is **PamisVPN**, an Android VPN client (Kotlin, Jetpack Compose, Xray core via `libv2ray.aar`).

- Read `AGENT_TASK.md` first; it describes the goal (get a green CI build that produces an installable APK).
- Do **not** redesign the UI (black glass / crystal theme) or weaken the 3-stage health check in `HealthChecker.kt`.
- Only `core/CoreManager.kt` depends on the `libv2ray` AAR API. If compilation fails there, inspect the AAR with `javap` and adapt.
- Build with Gradle 8.10.2, JDK 17, compileSdk 35, minSdk 24. There is no Gradle wrapper jar; CI uses `gradle/actions/setup-gradle`.
- Never commit secrets or keystores.
- UI strings are Persian (RTL); keep them Persian.
