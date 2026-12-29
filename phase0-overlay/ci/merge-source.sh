#!/usr/bin/env bash
# Runs from /tmp copy of phase0-overlay so overwriting workspace files never edits a running script.
set -euo pipefail
test -f DevTab-android.zip || { echo "DevTab-android.zip missing"; exit 1; }

mkdir -p /tmp/devtab-unpacked
unzip -q DevTab-android.zip -d /tmp/devtab-unpacked
SRC=/tmp/devtab-unpacked/DevTab
test -f "$SRC/AGENTS.md"

# Copy original source except .github (workflow files must not be written by bot token).
tar -C "$SRC" --exclude='./.github' -cf - . | tar -C . -xf -
# Overlay Phase 0 non-workflow changes on top.
cp -a phase0-overlay/. ./
rm -rf phase0-overlay DevTab-android.zip

# Generate Gradle wrapper files (gradlew, wrapper jar and properties).
curl --retry 6 --retry-all-errors -fsSL -o /tmp/gradle-dist.zip https://services.gradle.org/distributions/gradle-8.11.1-bin.zip
mkdir -p /tmp/gradle-dist && unzip -q -o /tmp/gradle-dist.zip -d /tmp/gradle-dist
/tmp/gradle-dist/gradle-8.11.1/bin/gradle --no-daemon -q wrapper --gradle-version 8.11.1

git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
test -z "$(git status --porcelain -- .github)" || { echo "Refusing: .github changed in source import"; exit 1; }
git add -A
if git diff --cached --name-only | grep -q '^\.github/'; then
  echo "Refusing to commit .github paths with bot token"
  exit 1
fi
git commit -m "chore: import clean DevTab source tree with Phase 0 setup [skip ci]"
git push origin HEAD:main || {
  git pull --rebase origin main
  test -z "$(git status --porcelain -- .github)" || exit 1
  git push origin HEAD:main
}
SOURCE_COMMIT_SHA=$(git rev-parse HEAD)
echo "SOURCE_COMMIT_SHA=$SOURCE_COMMIT_SHA" >> "$GITHUB_ENV"
echo "Clean source tree committed to main: $SOURCE_COMMIT_SHA"
