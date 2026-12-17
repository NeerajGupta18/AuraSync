#!/usr/bin/env bash
# Runs after `npx cap add android`, because the android/ project is regenerated on every build.
set -euo pipefail
npx capacitor-assets generate --android --assetPath assets --iconBackgroundColor '#8b5cf6' --splashBackgroundColor '#0b0a1a'
