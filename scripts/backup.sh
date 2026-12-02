#!/bin/sh
# Copy the database to a file and check that the file can be read back.
# Usage: DATABASE_URL=postgresql://... scripts/backup.sh [folder]
set -eu
umask 077  # backups hold names, addresses and password hashes
: "${DATABASE_URL:?Set DATABASE_URL to the database to copy}"
folder="${1:-backups}"
mkdir -p "$folder"
file="$folder/storepilot-$(date -u +%Y%m%dT%H%M%SZ).dump"
pg_dump --format=custom --no-owner --dbname="$DATABASE_URL" --file="$file"
pg_restore --list "$file" >/dev/null
echo "$file"
