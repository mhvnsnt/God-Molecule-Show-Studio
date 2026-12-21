#!/bin/bash
# Manifest-only pass for all four owned apps (QR login first run).
set -e
DD="$(dirname "$0")/../depotdownloader/DepotDownloader"
for app in 389730 817130 1015500 1255630; do
  "$DD" -app "$app" -os windows -qr -remember-password -manifest-only -dir "manifests/$app"
done
