#!/usr/bin/env bash
# Download NYC Uber/Lyft (fhvhv) trip files into data/.
# Usage: ./download.sh 2024 2025
# Safe to re-run: finished files are skipped, partial ones are resumed.
set -euo pipefail

BASE="https://d37ci6vzurychx.cloudfront.net/trip-data"

if [[ $# -eq 0 ]]; then
  echo "Usage: $0 YEAR [YEAR...]" >&2
  exit 1
fi

cd "$(dirname "$0")/data"

for year in "$@"; do
  for month in {01..12}; do
    # Uber/Lyft files start in February 2019
    if [[ "$year-$month" == "2019-01" ]]; then
      continue
    fi

    file="fhvhv_tripdata_${year}-${month}.parquet"

    if [[ -f "$file" ]]; then
      echo "have $file, skipping"
      continue
    fi

    echo "downloading $file"
    wget -c -O "$file.part" "$BASE/$file"
    mv "$file.part" "$file"
    sleep 2
  done
done

echo "done"
