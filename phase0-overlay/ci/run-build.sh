#!/usr/bin/env bash
set -o pipefail
bash ./gradlew --no-daemon :app:clean :app:assembleDebug :app:assembleRelease :app:testDebugUnitTest --stacktrace 2>&1 | tee /tmp/devtab-build.log
