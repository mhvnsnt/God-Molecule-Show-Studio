#!/bin/bash
# Lawful own-copy selective pull. First run: QR scan with Steam mobile app.
# Usage: pull_owned.sh <app> <filelist> <dir>
set -e
DD="$(dirname "$0")/../depotdownloader/DepotDownloader"
"$DD" -app "$1" -os windows -qr -remember-password -filelist "$2" -dir "$3" -validate
