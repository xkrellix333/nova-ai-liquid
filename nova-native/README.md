# NOVA 2.0 — Native Android

This is the isolated native Android rewrite. It uses Kotlin, Jetpack Compose, encrypted local provider keys, and a dedicated GitHub Actions build. The existing NOVA 1.x branch remains untouched.

Initial milestone: native shell, chat screen, provider settings, and separate debug APK workflow. History, memory, streaming, files, voice, and migration are next milestones.

Build environment: JDK 17, Gradle 8.9, Android platform 35 and build-tools 35.0.0. SDK installation deliberately avoids the removed legacy `tools` package.
