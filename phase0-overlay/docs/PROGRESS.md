# Progress (update after every session)
Current phase: 0 (paused mid-phase: GitHub Actions billing quota)
Owner decisions from 2026-12-29 were written into `docs/RULES.md` before Phase 0 work started (M-01, M-02, M-05, M-06, M-08, R-11, U-01, C-09, S-12, D-08 and the open-questions/design lists).
Session notes (2026-12-29):
- Private repo https://github.com/Kero-holtz/DevTab created and verified private (public API/page return 404, default branch `main`).
- GitHub MCP token lacks `workflow` scope, so `.github/workflows/build-apk.yml` was created by the owner in GitHub web UI (verified byte-for-byte by git blob SHA cfcf31f8c9b6d5845ee81b34ab62916c8f8fa802). Non-workflow Phase 0 overlay files were staged in `phase0-overlay/` and `merge-source.sh` moves them into root when `DevTab-android.zip` is uploaded.
- Local verification run: fresh git clone build with `app/build.gradle.kts` + `ProjectModelTest.kt` succeeded (debug signed with scratch test keystore, release unsigned compile OK, 2 unit tests passed). `merge-source.sh` simulated locally: all 56 PNG SHA-256 hashes unchanged, zip and overlay removed, `.github` untouched, Gradle wrapper generated. `run-build.sh` and other CI shell scripts pass `bash -n`.
- CI NOT RUN: owner reports GitHub Actions billing quota resets in ~3 days. Per owner rule, stopped before Step 2 (zip upload) so no blocked/failed CI run is triggered and repo stays private. No accounts connected except GitHub already authorized by owner.
| Phase | Status | Gate evidence | Owner approved |
|---|---|---|---|
| 0 | in progress — paused until Actions quota reset or owner decision | Local fresh-clone compile/tests PASS. CI build, CI APK, emulator launch/screenshots and owner phone install still PENDING. | no |
| 1 | not started | | no |
| 2 | not started | | no |
| 3 | not started | | no |
| 4 | not started | | no |
| 5 | not started | | no |
| 6 | not started | | no |
| 7 | not started | | no |
| 8 | not started | | no |
| 9 | not started | | no |
