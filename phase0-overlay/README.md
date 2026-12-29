# DevTab (Android, Kotlin + Jetpack Compose)

Private, local-first developer workspace for the owner and a few friends. Android only (`app.devtab`, minimum Android 8.0 / API 26).

Read `AGENTS.md` and `docs/RULES.md` first. `docs/PROGRESS.md` tracks the current phase.

## Current state (Phase 0)
- The code in `app/` is still the original native Kotlin skeleton, which is far behind the design and rules. Phase 1 rewrites the UI to match `design-reference/devtab-prototype.html`. Do not treat this APK as the finished app.
- `design-reference/devtab-prototype.html` is the design truth; `design-reference/DevTab-design.apk` and `preview/` show that HTML in a WebView for reference only.
- `supabase/` is an incomplete draft and is not connected yet.

## Phone-only builds (no laptop needed)
GitHub Actions builds the app on GitHub's servers and publishes each phase's APK as a **private GitHub prerelease** (`phase-0-build-<run>` etc.) and a downloadable file in chat.

- CI uses JDK 17 and Gradle 8.11.1 (`./gradlew`) and runs `:app:assembleDebug`, `:app:assembleRelease` (compile check) and `:app:testDebugUnitTest`.
- CI also boots an emulator to install and launch the APK, check for crashes, and take screenshots.
- CI debug APKs are signed with **one test-only key** kept outside the repository (a private release asset named `ci-test-signing`). This lets new phase APKs install over older ones without uninstalling. **This key is never used for a production release.** Production signing in Phase 9 uses a separate key in CI secrets.

## Local command-line build (if ever used on a computer)
```
bash ./gradlew :app:assembleDebug :app:testDebugUnitTest
```
Blur uses liquid glass only on floating layers on Android 12+; older devices get a tinted fallback.

## Where things are
- `app/src/main/java/app/devtab/data/` models and repository interface
- `app/src/main/java/app/devtab/backend/` service interfaces and draft archive/crypto interfaces
- `app/src/main/java/app/devtab/ui/` Compose UI (to be rebuilt in Phase 1)
- `ci/` CI smoke and status scripts
- `tools/check_delivery.py` final delivery gate — never edit it to pass
