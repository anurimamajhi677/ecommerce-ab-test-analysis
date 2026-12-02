#!/bin/sh
# Downloads the public Udacity e-commerce A/B test dataset (ab_data.csv, ~16 MB) into data/
set -e
mkdir -p "$(dirname "$0")/data"
curl -sSfL -o "$(dirname "$0")/data/ab_data.csv" \
  https://raw.githubusercontent.com/nirupamaprv/Analyze-AB-test-Results/master/ab_data.csv
echo "Saved data/ab_data.csv"
