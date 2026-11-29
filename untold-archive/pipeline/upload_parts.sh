#!/usr/bin/env bash
# Upload a video to WoopSocial's storage in 10 MiB parts.
#   upload_parts.sh VIDEO.mp4 URL1 URL2 ...
# The URLs are the presigned part URLs from media_uploads_create_session, in order.
set -euo pipefail
video=$1; shift
tmp=$(mktemp -d)
split -b 10485760 -d -a 2 "$video" "$tmp/part"
i=0
for url in "$@"; do
  part=$(printf "%s/part%02d" "$tmp" "$i")
  code=$(curl -sS -o /dev/null -w "%{http_code}" -X PUT --data-binary @"$part" "$url")
  echo "$(basename "$video") part $((i + 1)): $code"
  [ "$code" = 200 ] || exit 1
  i=$((i + 1))
done
rm -rf "$tmp"
