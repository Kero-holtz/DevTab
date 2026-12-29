#!/usr/bin/env bash
# Test-only key stored as a private release asset outside git. Never used for production release builds.
set -euo pipefail
KS_DIR="$RUNNER_TEMP/devtab-keystore"
mkdir -p "$KS_DIR"
if gh release view ci-test-signing >/dev/null 2>&1; then
  gh release download ci-test-signing -p devtab-test.keystore -p keystore.properties -D "$KS_DIR" --clobber
else
  STORE_PASS=$(openssl rand -hex 24)
  keytool -genkeypair -v \
    -keystore "$KS_DIR/devtab-test.keystore" \
    -alias devtab_test -keyalg RSA -keysize 2048 -validity 10950 \
    -storepass "$STORE_PASS" -keypass "$STORE_PASS" \
    -dname "CN=DevTab CI Test Only, OU=Never Production, O=DevTab, C=US"
  printf 'storePassword=%s\nkeyPassword=%s\nkeyAlias=devtab_test\n' "$STORE_PASS" "$STORE_PASS" > "$KS_DIR/keystore.properties"
  gh release create ci-test-signing --prerelease \
    --title "CI test-only signing key (NOT for production)" \
    --notes "Signs CI debug APKs only so updates install over older CI builds. Never used for a production release."
  gh release upload ci-test-signing "$KS_DIR/devtab-test.keystore" "$KS_DIR/keystore.properties"
fi
STORE_PASS=$(grep '^storePassword=' "$KS_DIR/keystore.properties" | cut -d= -f2-)
KEY_PASS=$(grep '^keyPassword=' "$KS_DIR/keystore.properties" | cut -d= -f2-)
ALIAS=$(grep '^keyAlias=' "$KS_DIR/keystore.properties" | cut -d= -f2-)
echo "::add-mask::$STORE_PASS"
echo "::add-mask::$KEY_PASS"
{
  echo "DEVTAB_KEYSTORE_FILE=$KS_DIR/devtab-test.keystore"
  echo "DEVTAB_KEYSTORE_PASSWORD=$STORE_PASS"
  echo "DEVTAB_KEY_PASSWORD=$KEY_PASS"
  echo "DEVTAB_KEY_ALIAS=$ALIAS"
} >> "$GITHUB_ENV"
